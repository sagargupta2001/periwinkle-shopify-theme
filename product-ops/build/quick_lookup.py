"""Lookups whose action count does not grow with the catalogue (Operator build 32, Client build 33).

Shortcuts is slow per action, not per file name. The older lookups run several
actions for every file in a folder; these read all the names of a folder in one
action and let one regular expression pick the wanted ones. New Product has used
the same list -> Name -> Combine -> Match steps on iPhone since build 11.

Listing is also slow, about 10 ms per file, so LIVE products come from a short list
that the agent helper rewrites whenever it changes the register (refresh_lookup in
register_ops.py). The selected record itself is always read fresh.
"""
from shortcutlib import HAS_VALUE, IS, IS_NOT, NO_VALUE, attachment, named, text

RECORD_LINES = r"(?m)^pbs-[a-z]{3}-[0-9]{3,}(?=(?:\.json)?$)"
ANY_CATEGORY = "[A-Z]{3}"


def joined_names(s, contents):
    """Every name in a folder listing as one text, one per line; empty if there are none."""
    s.add("setvariable", WFVariableName="folderNames", WFInput=attachment(s.literal("")))
    some = s.if_(contents, HAS_VALUE)
    names = s.add("properties.files", output="File names", WFInput=attachment(contents), WFContentItemPropertyName="Name")
    joined = s.add("text.combine", output="Joined names", text=attachment(names), WFTextSeparator="New Lines")
    s.add("setvariable", WFVariableName="folderNames", WFInput=attachment(joined))
    s.end_if(some)
    return s.compose(named("folderNames"))


def has_name(s, names, *pattern):
    """A match only when one whole line is this name. Conflict copies never match."""
    return s.add("text.match", output="Matching name", text=text(names), WFMatchTextPattern=text("(?m)^", *pattern, "$"),
                 WFMatchTextCaseSensitive=True)


def root_names(s):
    contents = s.add("file.getfoldercontents", output="Root files", WFFolder=attachment(s.root), Recursive=False)
    s.add("setvariable", WFVariableName="setupRootNames", WFInput=attachment(joined_names(s, contents)))


def load_list(s):
    """Read views/lookup.json, the agent helper's list of LIVE products and photo records.

    It only says which record to open. Without it, or for a product it does not
    name, the folders are listed instead, so an old list costs time, not accuracy.
    """
    for variable, value in (("lookupReady", "no"), ("lookupLive", ""), ("lookupPhotos", "")):
        s.add("setvariable", WFVariableName=variable, WFInput=attachment(s.literal(value)))
    present = s.if_(has_name(s, joined_names(s, s.list_folder("views")), r"lookup(?:\.json)?"), HAS_VALUE)
    saved = s.add("detect.dictionary", output="Lookup list", WFInput=attachment(s.get("views/lookup.json")))
    known = s.if_(s.compose(s.field(saved, "version")), IS, string="1")
    for variable, key in (("lookupLive", "live"), ("lookupPhotos", "photos")):
        s.add("setvariable", WFVariableName=variable, WFInput=attachment(s.compose(s.field(saved, key))))
    s.add("setvariable", WFVariableName="lookupReady", WFInput=attachment(s.literal("yes")))
    s.end_if(known)
    s.end_if(present)


def open_row(s, lower, status):
    """Open one current record. If it has moved, rowFound stays "no" and the search goes on."""
    s.add("setvariable", WFVariableName="rowFile", WFInput=attachment(s.get("register/", status, "/", lower, ".json")))
    opened = s.if_(named("rowFile"), HAS_VALUE)
    s.add("setvariable", WFVariableName="rowStatus", WFInput=attachment(s.literal(status)))
    s.add("setvariable", WFVariableName="rowFound", WFInput=attachment(s.literal("yes")))
    s.end_if(opened)


def find_row(s, lower, *, will_save=False):
    """Sets rowFile and rowStatus. LIVE products come from the list; others from their folders.

    will_save: a product missing from the list is looked for in LIVE first, though that is
    slower. While a publication syncs, a phone can hold the new LIVE row, the old READY row
    and the old list. Saving to the old row would bring it back.
    """
    empty = s.add("text.match", output="Empty row", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    for variable in ("rowFile", "rowStatus"):
        s.add("setvariable", WFVariableName=variable, WFInput=attachment(empty))
    s.add("setvariable", WFVariableName="rowFound", WFInput=attachment(s.literal("no")))
    listed = s.if_(has_name(s, named("lookupLive"), lower), HAS_VALUE)
    open_row(s, lower, "LIVE")
    s.end_if(listed)

    def search(statuses):
        for status in statuses:
            searching = s.if_(named("rowFound"), IS, string="no")
            contents = s.list_folder("register/", status)
            s.mark("listed " + status)
            found = s.if_(has_name(s, joined_names(s, contents), lower, r"(?:\.json)?"), HAS_VALUE)
            open_row(s, lower, status)
            s.end_if(found)
            s.end_if(searching)

    elsewhere = s.if_(named("rowFound"), IS, string="no")
    furthest_first = list(reversed(s.statuses))
    if will_save:
        search(furthest_first)
    else:
        ready = s.if_(named("lookupReady"), IS, string="yes")
        search(furthest_first[1:] + furthest_first[:1])  # Not on the LIVE list, so try that long folder last.
        s.else_(ready)
        search(furthest_first)
        s.end_if(ready)
    s.end_if(elsewhere)


def metadata_file(s, directory, lower, prefix):
    """Sets and returns <prefix>File and <prefix>Found. A file is opened only when it is known to exist.

    A product is only made ready or published from its photo record, and the list
    names the other photo records, so those open directly. Otherwise the folder is
    listed first. The older photo-links folder may not exist, so the root is checked.
    """
    if not s.checked:
        raise ValueError("Quick lookups need the setup check first")
    s.add("setvariable", WFVariableName=prefix + "Found", WFInput=attachment(s.literal("no")))

    def open_file():
        s.add("setvariable", WFVariableName=prefix + "File", WFInput=attachment(s.get(directory, "/", lower, ".json")))
        opened = s.if_(named(prefix + "File"), HAS_VALUE)
        s.add("setvariable", WFVariableName=prefix + "Found", WFInput=attachment(s.literal("yes")))
        s.end_if(opened)

    def search():
        present = s.if_(has_name(s, joined_names(s, s.list_folder(directory)), lower, r"(?:\.json)?"), HAS_VALUE)
        open_file()
        s.end_if(present)

    if directory == "galleries":
        known = s.if_(has_name(s, s.compose(named("rowStatus"), "\n", named("lookupPhotos")),
                               "(?:READY_TO_PUBLISH|LIVE|", lower, ")"), HAS_VALUE)
        open_file()
        s.else_(known)
        search()
        s.end_if(known)
    else:
        root_names(s)
        folder = s.if_(has_name(s, named("setupRootNames"), directory), HAS_VALUE)
        search()
        s.end_if(folder)
    return named(prefix + "File"), named(prefix + "Found")


def superseded_pattern(labels):
    """A line whose SKU appears again in a later status: the leftover of an interrupted move."""
    return r"(?m)^(PBS-[A-Z]{3}-[0-9]{3,}) · (?:" + "|".join(labels) + r")$(?=[\s\S]*^\1 · )"


def browse(s, categories, status_labels, *, live_first=False):
    """Choose a product by status and category; sets rowFile/rowStatus and returns its key.

    status_labels must run from the first status to the furthest one. live_first only
    changes the order shown.
    """
    status_filter = s.pick("Which product status?", ["All statuses"] + list(status_labels.values()))
    category = s.pick("Which category?", ["All categories"] + [f"{label} ({code})" for label, code in categories])
    listed = []
    for status, label in status_labels.items():
        if status == "LIVE":
            ready = s.if_(named("lookupReady"), IS, string="yes")
            s.add("setvariable", WFVariableName="liveNames", WFInput=attachment(s.compose(named("lookupLive"))))
            s.else_(ready)
            s.add("setvariable", WFVariableName="liveNames", WFInput=attachment(joined_names(s, s.list_folder("register/", status))))
            s.end_if(ready)
            names = named("liveNames")
        else:
            names = joined_names(s, s.list_folder("register/", status))
        keys = s.add("text.match", output="Record keys", text=text(names), WFMatchTextPattern=RECORD_LINES, WFMatchTextCaseSensitive=True)
        skus = s.add("text.changecase", output="Listed SKUs", text=text(keys), WFCaseType="UPPERCASE")
        listed += [s.add("text.replace", output="Labelled SKUs", WFInput=text(skus), WFReplaceTextFind=r"(?m)^(PBS-[A-Z]{3}-[0-9]{3,})$",
                         WFReplaceTextReplace="$1 · " + label, WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True), "\n"]
    # Furthest status wins, as in find_row(). Drop leftovers before filtering, so an
    # interrupted move cannot show an old copy under its previous status.
    current = s.add("text.replace", output="Current products", WFInput=text(*listed),
                    WFReplaceTextFind=superseded_pattern(list(status_labels.values())[:-1]), WFReplaceTextReplace="",
                    WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
    if live_first:
        groups = [s.add("text.match", output=label + " products", text=text(current), WFMatchTextPattern="(?m)^PBS-.+ · " + label + "$",
                        WFMatchTextCaseSensitive=True) for label in reversed(status_labels.values())]
        current = s.compose(*[part for group in groups for part in (group, "\n")])

    s.add("setvariable", WFVariableName="browserCategory", WFInput=attachment(s.literal(ANY_CATEGORY)))
    one_category = s.if_(category, IS_NOT, string="All categories")
    code = s.add("text.match", output="Category code", text=text(category),
                 WFMatchTextPattern=r"[A-Z]{3}(?=\)$)", WFMatchTextCaseSensitive=True)
    s.add("setvariable", WFVariableName="browserCategory", WFInput=attachment(s.compose(code)))
    s.end_if(one_category)
    s.add("setvariable", WFVariableName="browserStatus", WFInput=attachment(s.literal("(?:" + "|".join(status_labels.values()) + ")")))
    one_status = s.if_(status_filter, IS_NOT, string="All statuses")
    s.add("setvariable", WFVariableName="browserStatus", WFInput=attachment(status_filter))
    s.end_if(one_status)
    choices = s.add("text.match", output="Products", text=text(current), WFMatchTextCaseSensitive=True,
                    WFMatchTextPattern=text("(?m)^PBS-", named("browserCategory"), "-[0-9]{3,} · ", named("browserStatus"), "$"))
    s.add("setvariable", WFVariableName="browserChoices", WFInput=attachment(choices))
    s.stop_if_empty("browserChoices", "No matching products", "No current products match those filters. Try another status or category.")

    choice = s.choose("Choose a product", "browserChoices")
    sku = s.add("text.match", output="Selected SKU", text=text(choice), WFMatchTextPattern=r"^PBS-[A-Z]{3}-[0-9]{3,}", WFMatchTextCaseSensitive=True)
    lower = s.add("text.changecase", output="Selected key", text=text(sku), WFCaseType="lowercase")
    chosen_status = s.compose(s.add("text.match", output="Selected status", text=text(choice), WFMatchTextPattern=r"(?<= · ).+$", WFMatchTextCaseSensitive=True))
    empty = s.add("text.match", output="Empty row", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    for variable in ("rowFile", "rowStatus"):
        s.add("setvariable", WFVariableName=variable, WFInput=attachment(empty))
    for status, label in status_labels.items():
        here = s.if_(chosen_status, IS, string=label)
        s.add("setvariable", WFVariableName="rowFile", WFInput=attachment(s.get("register/", status, "/", lower, ".json")))
        s.add("setvariable", WFVariableName="rowStatus", WFInput=attachment(s.literal(status)))
        s.end_if(here)
    # The list can sit open while an agent moves the product on. Search again if it has gone.
    moved = s.if_(named("rowFile"), NO_VALUE)
    find_row(s, lower)
    s.end_if(moved)
    return lower
