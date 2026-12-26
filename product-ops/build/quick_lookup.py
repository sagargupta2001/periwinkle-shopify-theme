"""Lookups whose action count does not grow with the catalogue (Operator build 29).

Shortcuts is slow per action, not per file name. The older lookups run several
actions for every file in a folder; these read all the names of a folder in one
action and let one regular expression pick the wanted ones. New Product has used
the same list -> Name -> Combine -> Match steps on iPhone since build 11.

Nothing is cached. Every run lists the folders again and reads the selected
record itself, so there is no index that could go stale or need a writer.
Stores opt in with quick=True; the Client keeps the older lookups.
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


def find_row(s, lower):
    """Sets rowFile and rowStatus. Looks in the furthest status first and stops there."""
    empty = s.add("text.match", output="Empty row", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
    for variable in ("rowFile", "rowStatus"):
        s.add("setvariable", WFVariableName=variable, WFInput=attachment(empty))
    s.add("setvariable", WFVariableName="rowFound", WFInput=attachment(s.literal("no")))
    for status in reversed(s.statuses):
        searching = s.if_(named("rowFound"), IS, string="no")
        match = has_name(s, joined_names(s, s.list_folder("register/", status)), lower, r"(?:\.json)?")
        found = s.if_(match, HAS_VALUE)
        s.add("setvariable", WFVariableName="rowFile", WFInput=attachment(s.get("register/", status, "/", lower, ".json")))
        s.add("setvariable", WFVariableName="rowStatus", WFInput=attachment(s.literal(status)))
        s.add("setvariable", WFVariableName="rowFound", WFInput=attachment(s.literal("yes")))
        s.end_if(found)
        s.end_if(searching)


def metadata_file(s, directory, lower, prefix):
    """read_metadata_file() without its two loops. A file is opened only after its name was listed.

    setupRootNames comes from this run's setup check, so a folder that does not
    exist (photo-links on a new system) is never requested.
    """
    if not s.checked:
        raise ValueError("Quick lookups need the folder names listed by the setup check")
    s.add("setvariable", WFVariableName=prefix + "Found", WFInput=attachment(s.literal("no")))
    folder = s.if_(has_name(s, named("setupRootNames"), directory), HAS_VALUE)
    match = has_name(s, joined_names(s, s.list_folder(directory)), lower, r"(?:\.json)?")
    present = s.if_(match, HAS_VALUE)
    s.add("setvariable", WFVariableName=prefix + "File", WFInput=attachment(s.get(directory, "/", lower, ".json")))
    s.add("setvariable", WFVariableName=prefix + "Found", WFInput=attachment(s.literal("yes")))
    s.end_if(present)
    s.end_if(folder)
    return named(prefix + "File"), named(prefix + "Found")


def superseded_pattern(labels):
    """A line whose SKU appears again in a later status: the leftover of an interrupted move."""
    return r"(?m)^(PBS-[A-Z]{3}-[0-9]{3,}) · (?:" + "|".join(labels) + r")$(?=[\s\S]*^\1 · )"


def browse(s, categories, status_labels):
    """Choose a product by status and category; sets rowFile/rowStatus and returns its key.

    status_labels must run from the first status to the furthest one.
    """
    status_filter = s.pick("Which product status?", ["All statuses"] + list(status_labels.values()))
    category = s.pick("Which category?", ["All categories"] + [f"{label} ({code})" for label, code in categories])

    listed = []
    for status, label in status_labels.items():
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
