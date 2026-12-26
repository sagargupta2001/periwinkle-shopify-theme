"""Complete Drive galleries for new intake, with the old album viewer as fallback."""
from photo_links import read_metadata_file, text_field
from shortcutlib import GREATER, HAS_VALUE, IS, IS_NOT, NO_VALUE, REPEAT_ITEM, attachment, named, text


def source_path_rule(lower):
    return text("^gallery-assets/", lower, r"/[a-zA-Z0-9/_-]+\.(?:jpg|jpeg|png|heic|heif|webp|tif|tiff)$")


def save_submission(s, lower, row, count, *, only_if_missing=False):
    # Preparing photos in the inactive snapshot must not create submissions.
    if s.preparation:
        active = s.if_(named("operationsMode"), IS, string="active")
    if only_if_missing:
        _, found = read_metadata_file(s, "products", lower, "submissionMarker")
        missing = s.if_(found, IS, string="no")
    content = s.compose('{"sku":"', row["sku"], '","costPrice":', row["costPrice"],
                        ',"sellingPrice":', row["sellingPrice"], ',"submittedAt":"', row["submittedAt"],
                        '","photoCount":', count, ',"weightGrams":', row.get("weightGrams", "null"),
                        ',"weightBasis":"', row.get("weightBasis", ""), '","weightSource":"', row.get("weightSource", "unknown"),
                        '","material":"', s.json_string_content(row.get("material", "")), '"',
                        s.initial_quantity_json(row), '}')
    s.save(content, "products/", lower, ".json")
    if only_if_missing:
        s.end_if(missing)
    if s.preparation:
        s.end_if(active)


def gallery_log(s, *args):
    # Staged gallery manifests/history carry actor and reason themselves.
    # Keep the production activity stream untouched until cutover.
    if s.preparation:
        active = s.if_(named("operationsMode"), IS, string="active")
    s.log(*args)
    if s.preparation:
        s.end_if(active)


def copy_source_assets(s, lower, photos, revision):
    """Copy just newly selected originals; return JSON fragments and a count."""
    empty = s.add("text.match", output="Empty asset list", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="sourceEntries", WFInput=attachment(empty))
    s.add("setvariable", WFVariableName="sourceIndex", WFInput=attachment(s.literal("0")))
    loop = s.each(photos)
    index = s.add("calculateexpression", output="Source number", Input=text(named("sourceIndex"), "+1"))
    s.add("setvariable", WFVariableName="sourceIndex", WFInput=attachment(index))
    extension = s.add("properties.files", output="Source extension", WFInput=attachment(REPEAT_ITEM), WFContentItemPropertyName="File Extension")
    extension = s.add("text.changecase", output="Source extension key", text=text(extension), WFCaseType="lowercase")
    supported = s.add("text.match", output="Supported photo", text=text(extension),
                      WFMatchTextPattern=r"^(?:jpg|jpeg|png|heic|heif|webp|tif|tiff)$", WFMatchTextCaseSensitive=True)
    bad = s.if_(supported, NO_VALUE)
    s.alert("Photo format needs checking", "This photo has no supported file extension. Its bytes have not been renamed as another format. Use a JPEG, PNG or HEIC source and resume from Fix Product; do not create another SKU.")
    s.stop()
    s.end_if(bad)
    asset_name = s.compose(index, ".", extension)
    path = s.compose("gallery-assets/", lower, "/", revision, "/", asset_name)
    saved = s.save(REPEAT_ITEM, path, name=text(asset_name))
    # Read the saved item to ensure the copy is materialized before the manifest.
    saved_name = s.add("properties.files", output="Saved photo name", WFInput=attachment(saved), WFContentItemPropertyName="Name")
    missing = s.if_(saved_name, NO_VALUE)
    s.alert("Photo copy is incomplete", "Open the shared folder and let it sync, then resume from Fix Product. Do not submit another product.")
    s.stop()
    s.end_if(missing)
    entry = s.compose('{"assetId":"', revision, "-", index, '","path":"', path, '"}')
    s.add("appendvariable", WFVariableName="sourceEntries", WFInput=attachment(entry))
    s.end_each(loop)
    entries = s.add("text.combine", output="Source manifest entries", text=attachment(named("sourceEntries")),
                    WFTextSeparator="Custom", WFTextCustomSeparator=",")
    return entries, s.compose(named("sourceIndex"))


def save_source_gallery(s, lower, sku, submitted, photos, count, *, reason="intake"):
    """Save originals first, immutable revision next, current pointer last.

    A stopped copy leaves only unreferenced files or a pending submission. Repeating
    photo management creates a fresh revision, retaining the previous assets.
    """
    date = s.add("date", output="Gallery date", WFDateActionMode="Current Date")
    revision = s.add("format.date", output="Gallery revision", WFDate=text(date),
                     WFDateFormatStyle="Custom", WFDateFormat="yyyyMMddHHmmssSSS")
    existing, found = read_metadata_file(s, "galleries", lower, "previousGallery")
    previous = s.if_(found, IS, string="yes")
    # Keep the exact previous manifest before replacing it, including any cover.
    s.save(existing, "gallery-history/", lower, "/", revision, "-previous.json")
    s.end_if(previous)
    entries, copied_count = copy_source_assets(s, lower, photos, revision)
    manifest = s.compose('{"version":2,"sku":"', sku, '","submittedAt":"', submitted,
                         '","revision":"', revision, '","expectedCount":', count, ',"savedCount":', copied_count,
                         ',"state":"complete","verification":"confirmed","source":"shortcut","actor":"', s.role, '",',
                         '"reason":"', reason, '","sources":[', entries,
                         '],"generated":[],"cover":null,"imageApproval":"pending"}')
    s.save(manifest, "gallery-history/", lower, "/", revision, ".json")
    s.save(manifest, "galleries/", lower, ".json")
    return manifest


def show_drive_gallery(s, lower, submitted=None, *, originals=True):
    """Preview durable cover first, then every original; caller owns fallback.

    originals=False opens a single image: the cover, or the first original when
    there is no cover yet. Each original not on the phone is a separate download.
    """
    s.add("setvariable", WFVariableName="galleryPhotoCount", WFInput=attachment(s.literal("Not recorded (legacy)")))
    s.add("setvariable", WFVariableName="galleryCoverStatus", WFInput=attachment(s.literal("Pending")))
    file, found = read_metadata_file(s, "galleries", lower, "driveGallery")
    has = s.if_(found, IS, string="yes")
    gallery = s.add("detect.dictionary", output="Drive gallery", WFInput=attachment(file))
    actual_sku = s.add("text.changecase", output="Gallery SKU key", text=text(s.field(gallery, "sku")), WFCaseType="lowercase")
    wrong = s.if_(actual_sku, IS_NOT, string=text(lower))
    s.alert("Gallery identity differs", "This gallery belongs to another SKU. Ask the operator to reconcile it before continuing.")
    s.stop()
    s.end_if(wrong)
    if submitted is not None:
        identity = text_field(s, gallery, "submittedAt")
        wrong = s.if_(identity, IS_NOT, string=text(submitted))
        s.alert("Gallery submission differs", "The saved gallery belongs to an earlier submission using this SKU. Ask the operator to reconcile it.")
        s.stop()
        s.end_if(wrong)
    sources = s.field(gallery, "sources")
    count = s.add("count", output="Source photo count", Input=attachment(sources), WFCountType="Items")
    s.add("setvariable", WFVariableName="galleryPhotoCount", WFInput=attachment(count))
    state = text_field(s, gallery, "state")
    complete = s.if_(state, IS, string="complete")
    if not originals:
        s.add("setvariable", WFVariableName="galleryImageShown", WFInput=attachment(s.literal("no")))
    cover = s.field(gallery, "cover")
    cover_text = s.compose(cover)
    has_cover = s.if_(cover_text, IS_NOT, string="")
    not_null = s.if_(cover_text, IS_NOT, string="null")
    cover_path = text_field(s, cover, "path")
    safe_cover = s.add("text.match", output="Safe cover path", text=text(cover_path),
                       WFMatchTextPattern=text("^gallery-assets/", lower, r"/[a-zA-Z0-9/_-]+\.(?:jpg|jpeg|png|webp)$"), WFMatchTextCaseSensitive=True)
    present = s.if_(safe_cover, HAS_VALUE)
    approval = text_field(s, gallery, "imageApproval")
    s.add("setvariable", WFVariableName="galleryCoverStatus", WFInput=attachment(s.literal("Approved hero")))
    draft = s.if_(approval, IS_NOT, string="approved")
    retained = s.if_(text_field(s, gallery, "coverState"), IS, string="retained_pending_review")
    s.add("setvariable", WFVariableName="galleryCoverStatus", WFInput=attachment(s.literal("Previous cover · source review pending")))
    s.else_(retained)
    s.add("setvariable", WFVariableName="galleryCoverStatus", WFInput=attachment(s.literal("Draft image")))
    s.alert("Draft image", "This generated cover still needs approval. Product publication status is separate.")
    s.end_if(retained)
    s.end_if(draft)
    s.add("previewdocument", WFInput=attachment(s.get(cover_path)))
    if not originals:
        s.add("setvariable", WFVariableName="galleryImageShown", WFInput=attachment(s.literal("yes")))
    s.end_if(present)
    s.end_if(not_null)
    s.end_if(has_cover)
    if originals:
        sources = s.field(gallery, "sources")
        empty = s.add("text.match", output="Empty gallery preview", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
        s.add("setvariable", WFVariableName="driveGalleryPhotos", WFInput=attachment(empty))
        loop = s.each(sources)
        path = text_field(s, REPEAT_ITEM, "path")
        valid = s.add("text.match", output="Safe source path", text=text(path),
                      WFMatchTextPattern=source_path_rule(lower), WFMatchTextCaseSensitive=True)
        safe = s.if_(valid, HAS_VALUE)
        s.add("appendvariable", WFVariableName="driveGalleryPhotos", WFInput=attachment(s.get(path)))
        s.end_if(safe)
        s.end_each(loop)
        s.add("previewdocument", WFInput=attachment(named("driveGalleryPhotos")))
    else:
        loop = s.each(s.field(gallery, "sources"))
        unseen = s.if_(named("galleryImageShown"), IS, string="no")
        path = text_field(s, REPEAT_ITEM, "path")
        valid = s.add("text.match", output="Safe source path", text=text(path), WFMatchTextPattern=source_path_rule(lower), WFMatchTextCaseSensitive=True)
        safe = s.if_(valid, HAS_VALUE)
        s.add("previewdocument", WFInput=attachment(s.get(path)))
        s.add("setvariable", WFVariableName="galleryImageShown", WFInput=attachment(s.literal("yes")))
        s.end_if(safe)
        s.end_if(unseen)
        s.end_each(loop)
    s.else_(complete)
    s.alert("Photos pending", "This gallery did not finish saving. Use Fix Product → Manage product photos to resume. Do not submit another SKU.")
    s.end_if(complete)
    s.end_if(has)
    return found


def replace_complete_gallery(s, lower, row):
    s.alert("Confirm the physical piece", "Select the complete gallery for ", row["sku"], ". Include a full-piece photo with its physical SKU label where possible. Do not mix different products. The previous revision will be kept.")
    reason = s.json_safe(s.ask("Why are you updating these photos?"))
    photos = s.add("selectphoto", output="Replacement source gallery", WFSelectMultiplePhotos=True)
    count = s.add("count", output="Replacement photo count", Input=attachment(photos), WFCountType="Items")
    none = s.if_(count, IS, number=0)
    s.stop()
    s.end_if(none)
    s.add("previewdocument", WFInput=attachment(photos))
    confirm = s.pick(text("All ", count, " photos belong to ", row["sku"], "? This replaces the current selection and resets generated-image approval."),
                     ["Save complete gallery", "Cancel"])
    yes = s.if_(confirm, IS, string="Save complete gallery")
    save_source_gallery(s, lower, row["sku"], row["submittedAt"], photos, count, reason=reason)
    iso, time_id = s.stamps()
    gallery_log(s, time_id, iso, lower, "gallery-corrected", row["sku"], "GALLERY_REPLACED", "previous revision retained", "confirmed", s.role, reason)
    save_submission(s, lower, row, count, only_if_missing=True)
    s.alert("Gallery saved", "All selected originals are stored in Drive. Any previous generated gallery needs a fresh review before reuse.")
    s.end_if(yes)


def existing_source_json(s, lower, entry):
    """Keep the original file identity/path/hash; never recopy retained photos."""
    asset_id, path = text_field(s, entry, "assetId"), text_field(s, entry, "path")
    for value, pattern in [(asset_id, r"^[a-zA-Z0-9_-]+$"),
                           (path, source_path_rule(lower))]:
        valid = s.add("text.match", output="Valid retained source", text=text(value), WFMatchTextPattern=pattern, WFMatchTextCaseSensitive=True)
        invalid = s.if_(valid, NO_VALUE)
        s.alert("Source gallery needs review", "A saved photo reference is invalid. No current gallery has been changed.")
        s.stop()
        s.end_if(invalid)
    sha = text_field(s, entry, "sha256")
    s.add("setvariable", WFVariableName="retainedHashJson", WFInput=attachment(s.literal("")))
    has_hash = s.if_(sha, IS_NOT, string="")
    not_null = s.if_(sha, IS_NOT, string="null")
    valid = s.add("text.match", output="Valid retained hash", text=text(sha), WFMatchTextPattern=r"^[a-f0-9]{64}$", WFMatchTextCaseSensitive=True)
    invalid = s.if_(valid, NO_VALUE)
    s.alert("Source hash needs review", "A saved photo hash is invalid. No current gallery has been changed.")
    s.stop()
    s.end_if(invalid)
    s.add("setvariable", WFVariableName="retainedHashJson", WFInput=attachment(s.compose(',"sha256":"', sha, '"')))
    s.end_if(not_null)
    s.end_if(has_hash)
    return s.compose('{"assetId":"', asset_id, '","path":"', path, '"', named("retainedHashJson"), '}')


def edit_source_gallery(s, lower, row, gallery, original_file, operation):
    """Replace/remove one source or append new sources, with one final commit."""
    original_revision = text_field(s, gallery, "revision")
    sources = s.field(gallery, "sources")
    old_count = s.add("count", output="Current photo count", Input=attachment(sources), WFCountType="Items")
    s.add("setvariable", WFVariableName="selectedPhotoNumber", WFInput=attachment(s.literal("")))
    choosing_one = s.if_(operation, IS_NOT, string="Add photos")
    empty = s.add("text.match", output="Empty source choices", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="photoChoices", WFInput=attachment(empty))
    s.add("setvariable", WFVariableName="photoChoiceIndex", WFInput=attachment(s.literal("0")))
    loop = s.each(sources)
    index = s.add("calculateexpression", output="Photo choice number", Input=text(named("photoChoiceIndex"), "+1"))
    s.add("setvariable", WFVariableName="photoChoiceIndex", WFInput=attachment(index))
    s.add("appendvariable", WFVariableName="photoChoices", WFInput=attachment(s.compose("Photo ", index)))
    s.end_each(loop)
    chosen = s.choose(text(operation, " for ", row["sku"], ". Photo numbers follow the gallery order."), "photoChoices")
    number = s.add("text.match", output="Selected photo number", text=text(chosen), WFMatchTextPattern=r"(?<=^Photo )[1-9][0-9]*$", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="selectedPhotoNumber", WFInput=attachment(s.compose(number)))
    # A separate loop avoids iOS's nested Repeat Item binding ambiguity.
    s.add("setvariable", WFVariableName="photoChoiceIndex", WFInput=attachment(s.literal("0")))
    loop = s.each(sources)
    index = s.add("calculateexpression", output="Photo choice number", Input=text(named("photoChoiceIndex"), "+1"))
    s.add("setvariable", WFVariableName="photoChoiceIndex", WFInput=attachment(index))
    chosen_index = s.if_(s.compose(index), IS, string=text(named("selectedPhotoNumber")))
    existing_source_json(s, lower, REPEAT_ITEM)
    s.add("setvariable", WFVariableName="selectedPhotoPath", WFInput=attachment(text_field(s, REPEAT_ITEM, "path")))
    s.end_if(chosen_index)
    s.end_each(loop)
    s.add("previewdocument", WFInput=attachment(s.get(named("selectedPhotoPath"))))
    s.end_if(choosing_one)
    answer = s.json_safe(s.ask("Brief reason for this photo correction"))
    s.add("setvariable", WFVariableName="photoEditReason", WFInput=attachment(answer))
    blank = s.if_(answer, IS, string="")
    s.add("setvariable", WFVariableName="photoEditReason", WFInput=attachment(operation))
    s.end_if(blank)
    date = s.add("date", output="Gallery edit date", WFDateActionMode="Current Date")
    revision = s.add("format.date", output="Gallery edit revision", WFDate=text(date), WFDateFormatStyle="Custom", WFDateFormat="yyyyMMddHHmmssSSS")
    s.add("setvariable", WFVariableName="addedSourceJson", WFInput=attachment(s.literal("")))
    s.add("setvariable", WFVariableName="addedSourceCount", WFInput=attachment(s.literal("0")))
    adding = s.if_(operation, IS_NOT, string="Remove one photo")
    replace = s.if_(operation, IS, string="Replace one photo")
    selected = s.add("selectphoto", output="One replacement photo", WFSelectMultiplePhotos=False)
    s.add("setvariable", WFVariableName="newSourcePhotos", WFInput=attachment(selected))
    s.else_(replace)
    selected = s.add("selectphoto", output="Additional source photos", WFSelectMultiplePhotos=True)
    s.add("setvariable", WFVariableName="newSourcePhotos", WFInput=attachment(selected))
    s.end_if(replace)
    count = s.add("count", output="New photo count", Input=attachment(named("newSourcePhotos")), WFCountType="Items")
    no_photos = s.if_(count, IS, number=0)
    s.stop()
    s.end_if(no_photos)
    replace = s.if_(operation, IS, string="Replace one photo")
    not_one = s.if_(count, IS_NOT, number=1)
    s.alert("Choose one replacement", "Only the selected photo is being replaced. Select exactly one new image.")
    s.stop()
    s.end_if(not_one)
    s.end_if(replace)
    added, copied = copy_source_assets(s, lower, named("newSourcePhotos"), revision)
    s.add("setvariable", WFVariableName="addedSourceJson", WFInput=attachment(added))
    s.add("setvariable", WFVariableName="addedSourceCount", WFInput=attachment(copied))
    s.end_if(adding)
    empty = s.add("text.match", output="Empty proposed entries", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="proposedEntries", WFInput=attachment(empty))
    s.add("setvariable", WFVariableName="editPhotoIndex", WFInput=attachment(s.literal("0")))
    loop = s.each(sources)
    index = s.add("calculateexpression", output="Editing photo number", Input=text(named("editPhotoIndex"), "+1"))
    s.add("setvariable", WFVariableName="editPhotoIndex", WFInput=attachment(index))
    targeted = s.if_(s.compose(index), IS, string=text(named("selectedPhotoNumber")))
    replace = s.if_(operation, IS, string="Replace one photo")
    s.add("appendvariable", WFVariableName="proposedEntries", WFInput=attachment(named("addedSourceJson")))
    s.end_if(replace)
    s.else_(targeted)
    retained = existing_source_json(s, lower, REPEAT_ITEM)
    s.add("appendvariable", WFVariableName="proposedEntries", WFInput=attachment(retained))
    s.end_if(targeted)
    s.end_each(loop)
    append = s.if_(operation, IS, string="Add photos")
    s.add("appendvariable", WFVariableName="proposedEntries", WFInput=attachment(named("addedSourceJson")))
    s.end_if(append)
    entries = s.add("text.combine", output="Proposed source entries", text=attachment(named("proposedEntries")), WFTextSeparator="Custom", WFTextCustomSeparator=",")
    proposal = s.compose('{"sources":[', entries, ']}')
    dictionary = s.add("detect.dictionary", output="Proposed sources", WFInput=attachment(proposal))
    new_sources = s.field(dictionary, "sources")
    new_count = s.add("count", output="Resulting photo count", Input=attachment(new_sources), WFCountType="Items")
    empty = s.add("text.match", output="Empty proposed preview", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="proposedPhotos", WFInput=attachment(empty))
    loop = s.each(new_sources)
    path = text_field(s, REPEAT_ITEM, "path")
    s.add("appendvariable", WFVariableName="proposedPhotos", WFInput=attachment(s.get(path)))
    s.end_each(loop)
    some = s.if_(new_count, GREATER, number=0)
    s.add("previewdocument", WFInput=attachment(named("proposedPhotos")))
    s.else_(some)
    s.alert("No source photos will remain", "This product will be marked Photos pending until sources are added again. The previous gallery is kept in history.")
    s.end_if(some)
    confirmation = s.pick(text(operation, " for ", row["sku"], "?\nPhotos: ", old_count, " → ", new_count,
                               "\nAdding photos keeps the current cover. Replacing or removing photos clears it. Updated sources need review before new Shopify images are used."), ["Save photo change", "Cancel"])
    save = s.if_(confirmation, IS, string="Save photo change")
    latest_file, found = read_metadata_file(s, "galleries", lower, "latestEditGallery")
    missing = s.if_(found, IS, string="no")
    s.alert("Gallery changed", "Reopen Manage product photos and review the current gallery before saving.")
    s.stop()
    s.end_if(missing)
    latest = s.add("detect.dictionary", output="Latest gallery", WFInput=attachment(latest_file))
    actual_revision = text_field(s, latest, "revision")
    stale = s.if_(actual_revision, IS_NOT, string=text(original_revision))
    s.alert("Gallery changed", "Another update was saved while you were choosing photos. Reopen the current gallery; your previous selection has not replaced it.")
    s.stop()
    s.end_if(stale)
    current_row = s.require_row(lower, row["sku"])
    actual_submission = s.compose(current_row["submittedAt"])
    stale = s.if_(actual_submission, IS_NOT, string=text(row["submittedAt"]))
    s.alert("Submission changed", "This SKU now belongs to another submission. No gallery change has been saved.")
    s.stop()
    s.end_if(stale)
    s.add("setvariable", WFVariableName="editedGalleryState", WFInput=attachment(s.literal("pending")))
    s.add("setvariable", WFVariableName="editedGalleryVerification", WFInput=attachment(s.literal("awaiting_sources")))
    some = s.if_(new_count, GREATER, number=0)
    s.add("setvariable", WFVariableName="editedGalleryState", WFInput=attachment(s.literal("complete")))
    s.add("setvariable", WFVariableName="editedGalleryVerification", WFInput=attachment(s.literal("confirmed")))
    s.end_if(some)
    s.add("setvariable", WFVariableName="retainedCoverJson", WFInput=attachment(s.literal("null")))
    s.add("setvariable", WFVariableName="editedCoverState", WFInput=attachment(s.literal("current")))
    append = s.if_(operation, IS, string="Add photos")
    old_cover = s.field(gallery, "cover")
    cover_text = s.compose(old_cover)
    has_cover = s.if_(cover_text, IS_NOT, string="")
    not_null = s.if_(cover_text, IS_NOT, string="null")
    # Serialize known asset fields; do not rely on dictionary-to-Text coercion.
    asset = existing_source_json(s, lower, old_cover)
    media_id = text_field(s, old_cover, "mediaId")
    retained = s.add("text.replace", output="Retained cover reference", WFInput=text(asset),
                     WFReplaceTextFind=r"}$", WFReplaceTextReplace=text(',"view":"hero","mediaId":"', s.json_string_content(media_id), '"}'),
                     WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="retainedCoverJson", WFInput=attachment(retained))
    s.add("setvariable", WFVariableName="editedCoverState", WFInput=attachment(s.literal("retained_pending_review")))
    s.end_if(not_null)
    s.end_if(has_cover)
    s.end_if(append)
    manifest = s.compose('{"version":2,"sku":"', row["sku"], '","submittedAt":"', row["submittedAt"],
                         '","revision":"', revision, '","expectedCount":', new_count, ',"savedCount":', new_count,
                         ',"state":"', named("editedGalleryState"), '","verification":"', named("editedGalleryVerification"),
                         '","source":"shortcut","actor":"', s.role, '","reason":"', named("photoEditReason"),
                         '","sources":[', entries, '],"generated":[],"cover":', named("retainedCoverJson"),
                         ',"coverState":"', named("editedCoverState"), '","imageApproval":"pending"}')
    s.save(original_file, "gallery-history/", lower, "/", revision, "-previous.json")
    s.save(manifest, "gallery-history/", lower, "/", revision, ".json")
    s.save(manifest, "galleries/", lower, ".json")
    iso, time_id = s.stamps()
    gallery_log(s, time_id, iso, lower, "gallery-edited", row["sku"], "GALLERY_EDITED", s.compose(old_count), s.compose(new_count), s.role, named("photoEditReason"))
    save_submission(s, lower, current_row, new_count, only_if_missing=True)
    s.alert("Photo change saved", "Photos: ", new_count, ". Other source files are unchanged. The previous gallery is kept in history.")
    s.end_if(save)


def manage_source_gallery(s, lower, row):
    s.add("setvariable", WFVariableName="galleryEditAction", WFInput=attachment(s.literal("Replace entire gallery")))
    file, found = read_metadata_file(s, "galleries", lower, "editableGallery")
    exists = s.if_(found, IS, string="yes")
    gallery = s.add("detect.dictionary", output="Editable gallery", WFInput=attachment(file))
    for key, expected in (("sku", row["sku"]), ("submittedAt", row["submittedAt"]), ("version", "2")):
        value = text_field(s, gallery, key)
        wrong = s.if_(value, IS_NOT, string=text(expected))
        s.alert("Gallery identity needs review", "The saved gallery does not match this product submission or supported format. Ask the operator to review it.")
        s.stop()
        s.end_if(wrong)
    state = text_field(s, gallery, "state")
    complete = s.if_(state, IS, string="complete")
    count = s.add("count", output="Editable photo count", Input=attachment(s.field(gallery, "sources")), WFCountType="Items")
    some = s.if_(count, GREATER, number=0)
    action = s.pick(text(row["sku"], " · ", count, " source photos\nWhat would you like to change?"),
                    ["Replace one photo", "Remove one photo", "Add photos", "Replace entire gallery", "Cancel"])
    s.add("setvariable", WFVariableName="galleryEditAction", WFInput=attachment(action))
    s.end_if(some)
    s.end_if(complete)
    s.end_if(exists)
    cancel = s.if_(named("galleryEditAction"), IS, string="Cancel")
    s.stop()
    s.end_if(cancel)
    entire = s.if_(named("galleryEditAction"), IS, string="Replace entire gallery")
    replace_complete_gallery(s, lower, row)
    s.stop()
    s.end_if(entire)
    edit_source_gallery(s, lower, row, gallery, file, named("galleryEditAction"))
