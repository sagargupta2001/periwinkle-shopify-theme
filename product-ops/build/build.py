#!/usr/bin/env python3
"""Builds and signs the Periwinkle shortcuts for one iCloud account.

    python3 build.py <folderref.shortcut> <output dir> [--role client|operator|all] [--only NAME]

<folderref.shortcut> is a shortcut made on that person's iPhone, holding one
"Get Contents of Folder" action pointed at the shared folder. See
docs/product-operations/building-and-signing.md, which also lists the iPhone
behaviours these shortcuts are written around.
"""
import argparse
import copy
import os
import plistlib
import struct
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortcutlib import GREATER, HAS_VALUE, IS, IS_NOT, NO_VALUE, REPEAT_ITEM, Shortcut, attachment, named, text
from label_printing import add_label_handoff
from photo_links import capture_album_snapshot, capture_intake_photo, link_product_photo, read_metadata_file, resolve_photo_reference, save_intake_photo_link, show_linked_photo as show_legacy_photo
from operations_config import BUILD, CATEGORIES, OPERATOR_BUILD, ROOT_ID, ROOT_NAME, SCHEMA_VERSION, WEIGHT_DEFAULTS
import quick_lookup
from drive_galleries import manage_source_gallery, save_source_gallery, save_submission, show_drive_gallery

STATUSES = ["NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE"]
SHARED_FOLDERS = ["products", "register", "log", "stock-requests", "galleries", "gallery-assets", "gallery-history", "views", "agent"]
REQUEST_STATUSES = ["PENDING", "COMPLETED", "REJECTED"]
NUMBER_RULE = r"^0*[1-9][0-9]*$"
PAD_FIND, PAD_REPLACE = r"^0*([0-9]{3,})$", "$1"  # Applied to "00" + number: 4 -> 004, 1000 -> 1000
FILE_RULE = r"^[a-z0-9][a-z0-9._-]*$"
PRICE_RULE = r"^[0-9]+(\.[0-9]+)?$"
URL_RULE = (r"^https://(www\.)?(periwinklebysherry\.com|periwinkle-by-sherry\.myshopify\.com)"
            r'''/(collections/[^/\s"\\]+/)?products/[^\s?#"\\]+([?#][^\s"\\]*)?$''')
ISO = "yyyy-MM-dd'T'HH:mm:ssZZZZZ"
ID = "yyyyMMddHHmmss"
PURPLE, BLUE = 2071128575, 946986751  # client shortcuts, operator shortcuts
STATUS_LABELS = {"NEW": "New", "IN_PROGRESS": "In progress", "READY_TO_PUBLISH": "Ready to publish", "LIVE": "Live"}
BUILD_FIXTURE = False
TIMED = False  # True adds "Copy speed check" to the Operator, for timing a lookup on a real iPhone
TEST_REVISION = 4


class Store(Shortcut):
    """A shortcut that reads and writes the shared folder."""

    statuses = STATUSES

    def __init__(self, name, folder, color, *, guard=False, preparation=False, quick=False, timed=False):
        super().__init__(name, color=color)
        self.preparation, self.quick, self.timed = preparation, quick, timed
        self.role = "client" if color == PURPLE else "operator"
        self.build = BUILD if self.role == "client" else OPERATOR_BUILD
        self.root = self.add("file", output="Periwinkle folder", WFFile=folder)
        self.checked = False
        if guard:
            self.begin()

    def begin(self):
        """Check the folder. The Operator asks its question first, then calls this."""
        if BUILD_FIXTURE:
            self.root = self.get("testing/build-22")
        self.check_setup()
        self.checked = True

    def check_setup(self):
        """Enumerate before parsing; a missing setting must never reach a writer."""
        self.add("setvariable", WFVariableName="settingsFound", WFInput=attachment(self.literal("no")))
        if self.quick:
            # This check took 3 seconds on iPhone, before any product was looked up. The settings
            # file is always there, so open it directly instead of listing the root for it.
            self.add("setvariable", WFVariableName="settingsFile", WFInput=attachment(self.get("settings.json")))
            opened = self.if_(named("settingsFile"), HAS_VALUE)
            self.add("setvariable", WFVariableName="settingsFound", WFInput=attachment(self.literal("yes")))
            self.end_if(opened)
        else:
            self.scan_setup_root()
        self.check_settings()

    def scan_setup_root(self):
        self.add("setvariable", WFVariableName="setupRootNames", WFInput=attachment(self.literal("")))
        loop = self.each(self.add("file.getfoldercontents", output="Root files", WFFolder=attachment(self.root), Recursive=False))
        filename = self.add("properties.files", output="Setup filename", WFInput=attachment(REPEAT_ITEM), WFContentItemPropertyName="Name")
        self.add("setvariable", WFVariableName="setupRootNames", WFInput=attachment(self.compose(named("setupRootNames"), "\n", filename)))
        match = self.add("text.match", output="Settings match", text=text(filename), WFMatchTextPattern=r"^settings(?:\.json)?$", WFMatchTextCaseSensitive=True)
        yes = self.if_(match, HAS_VALUE)
        self.add("setvariable", WFVariableName="settingsFile", WFInput=attachment(REPEAT_ITEM))
        self.add("setvariable", WFVariableName="settingsFound", WFInput=attachment(self.literal("yes")))
        self.end_if(yes)
        self.end_each(loop)

    def check_settings(self):
        absent = self.if_(named("settingsFound"), IS, string="no")
        self.alert("Operations folder needs setup", "Open the shared Periwinkle Operations folder and check sync. Ask the operator to finish migration. Nothing has been changed.")
        self.stop()
        self.end_if(absent)
        settings = self.add("detect.dictionary", output="Settings", WFInput=attachment(named("settingsFile")))
        if BUILD_FIXTURE:
            marker = self.compose(self.field(settings, "fixtureKey"))
            wrong = self.if_(marker, IS_NOT, string="periwinkle-build22-fixture")
            self.alert("Test fixture is missing", "Ask the operator to prepare the isolated test folder. No production records have been changed.")
            self.stop()
            self.end_if(wrong)
            self.alert("Test copy", "This shortcut uses isolated test records. Do not change Shopify or treat test SKUs as real submissions.")
        for key, expected in [("rootId", ROOT_ID), ("schemaVersion", str(SCHEMA_VERSION))]:
            actual = self.compose(self.field(settings, key))
            wrong = self.if_(actual, IS_NOT, string=expected)
            self.alert("Operations setup differs", "This shortcut needs the active Periwinkle Operations release. Check the selected folder, migration and installed build. Nothing has been changed.")
            self.stop()
            self.end_if(wrong)
        mode = self.compose(self.field(settings, "mode"))
        self.add("setvariable", WFVariableName="operationsMode", WFInput=attachment(mode))
        permitted = self.add("text.match", output="Allowed operations mode", text=text(mode),
                             WFMatchTextPattern=r"^(active|staging)$" if self.preparation else r"^active$",
                             WFMatchTextCaseSensitive=True)
        wrong = self.if_(permitted, NO_VALUE)
        self.alert("Operations setup differs", "The selected operations folder is not ready for this action. Nothing has been changed.")
        self.stop()
        self.end_if(wrong)
        minimum_text = self.compose(self.field(settings, "minimumShortcutBuild"))
        valid_minimum = self.add("text.match", output="Minimum build number", text=text(minimum_text), WFMatchTextPattern=r"^[0-9]+$", WFMatchTextCaseSensitive=True)
        invalid = self.if_(valid_minimum, NO_VALUE)
        self.alert("Setup needs a build number", "Ask the operator to restore the verified settings. Nothing has been changed.")
        self.stop()
        self.end_if(invalid)
        minimum = self.add("calculateexpression", output="Minimum build", Input=text(minimum_text, "+0"))
        old = self.if_(minimum, GREATER, number=self.build)
        self.alert("Update this shortcut", "Install the current Client or Operator release before continuing. Nothing has been changed.")
        self.stop()
        self.end_if(old)
        if self.quick:
            self.mark("settings read")
            quick_lookup.load_list(self)
            return
        def require_names(variable, names):
            for name in names:
                found = self.add("text.match", output="Required folder", text=text(named(variable)), WFMatchTextPattern="(?m)^" + name + "$", WFMatchTextCaseSensitive=True)
                missing = self.if_(found, NO_VALUE)
                self.alert("Operations folder is incomplete", "A required folder is missing: ", name, ". Open the shared folder to sync it, or ask the operator to repair setup. Nothing has been changed.")
                self.stop()
                self.end_if(missing)
        require_names("setupRootNames", SHARED_FOLDERS)
        # agent/tmp is Mac-local scratch, created on demand by Register.atomic().
        # iCloud excludes that reserved folder name, so it must not gate phones.
        for parent, names in [("register", STATUSES), ("stock-requests", REQUEST_STATUSES), ("agent", ["jobs", "transactions"])]:
            self.add("setvariable", WFVariableName="setupChildNames", WFInput=attachment(self.literal("")))
            loop = self.each(self.list_folder(parent))
            filename = self.add("properties.files", output="Child folder", WFInput=attachment(REPEAT_ITEM), WFContentItemPropertyName="Name")
            self.add("setvariable", WFVariableName="setupChildNames", WFInput=attachment(self.compose(named("setupChildNames"), "\n", filename)))
            self.end_each(loop)
            require_names("setupChildNames", names)

    def check_folders(self):
        """The Operator's folder check, needed only before it changes photos."""
        quick_lookup.root_names(self)
        every = "".join(rf"(?=[\s\S]*^{name}$)" for name in SHARED_FOLDERS)
        found = self.add("text.match", output="Required folders", text=text(named("setupRootNames")),
                         WFMatchTextPattern=r"(?m)\A" + every + r"[\s\S]", WFMatchTextCaseSensitive=True)
        missing = self.if_(found, NO_VALUE)
        self.alert("Operations folder is incomplete", "A required folder is missing. Open the shared folder to sync it, or repair its setup. Nothing has been changed.")
        self.stop()
        self.end_if(missing)

    def mark(self, stage):
        """Record when a stage finished, for the speed check. Does nothing unless TIMED."""
        if not self.timed:
            return
        date = self.add("date", output="Date", WFDateActionMode="Current Date")
        clock = self.add("format.date", output="Clock", WFDate=text(date), WFDateFormatStyle="Custom",
                         WFDateFormat=f"HH:mm:ss.SSS '{stage}'")
        self.add("appendvariable", WFVariableName="speedCheck", WFInput=attachment(clock))

    # Files
    def get(self, *path):
        return self.add("documentpicker.open", output="File", WFShowFilePicker=False, WFFile=attachment(self.root),
                        WFGetFilePath=text(*path), WFFileErrorIfNotFound=False)

    def lookup(self, folder, *name):
        """Gets a file that may not exist. On iPhone, Get File fails on a missing file unless
        the device has already loaded the folder, so the folder is listed first."""
        self.list_folder(folder)
        return self.get(folder, "/", *name)

    def save(self, content, *path, name="record.json"):
        # The name's extension decides the saved file's type, whatever the path says.
        named_item = self.add("setitemname", output="Named", WFInput=attachment(content), WFName=name,
                              WFDontIncludeFileExtension=False)
        return self.add("documentpicker.save", output="Saved", WFInput=attachment(named_item), WFAskWhereToSave=False,
                        WFFolder=attachment(self.root), WFFileDestinationPath=text(*path), WFSaveFileOverwrite=True)

    def archive(self, source, name, folder):
        """Moves a superseded record into its own timestamped folder, so every old version is kept.

        This must be the last thing a flow does with a record. On iPhone, using any value read
        from a file after that file has moved or been deleted stops the run with a "ToolDialogHandler"
        error, even if the value was first copied into a Text action.
        """
        date = self.add("date", output="Date", WFDateActionMode="Current Date")
        stamp = self.add("format.date", output="Time ID", WFDate=text(date), WFDateFormatStyle="Custom", WFDateFormat=ID)
        self.save(self.literal("Holds one replaced record."), folder, "/", stamp, "/_folder.json")
        target = self.get(folder, "/", stamp)
        self.add("file.move", output="Moved", WFFile=attachment(self.get(*source, "/", name, ".json")), WFFolder=attachment(target),
                 WFDestinationPath=attachment(target), WFReplaceExisting=True)

    def list_folder(self, *path):
        folder = self.get(*path)
        return self.add("file.getfoldercontents", output="Contents", WFFolder=attachment(folder), Recursive=False)

    # Values
    def literal(self, value, output="Text"):
        return self.add("gettext", output=output, WFTextActionText=text(value))

    def compose(self, *parts, output="Text"):
        return self.add("gettext", output=output, WFTextActionText=text(*parts))

    def stamps(self):
        date = self.add("date", output="Date", WFDateActionMode="Current Date")
        iso = self.add("format.date", output="Timestamp", WFDate=text(date), WFDateFormatStyle="Custom", WFDateFormat=ISO)
        rid = self.add("format.date", output="Time ID", WFDate=text(date), WFDateFormatStyle="Custom", WFDateFormat=ID)
        return iso, rid

    def json_safe(self, var):
        """Keeps free text from breaking a record: quotes and line breaks are replaced."""
        step = self.add("text.replace", output="Notes", WFInput=text(var), WFReplaceTextFind=r'["\\]',
                        WFReplaceTextReplace="'", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        return self.add("text.replace", output="Notes", WFInput=text(step), WFReplaceTextFind=r"\s*[\r\n]+\s*",
                        WFReplaceTextReplace=" ", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)

    def field(self, dictionary, key):
        return self.add("getvalueforkey", output=key, WFInput=attachment(dictionary), WFGetDictionaryValueType="Value",
                        WFDictionaryKey=key)

    def json_string_content(self, value):
        """Escape a free-text JSON string without changing quotes or composition."""
        result = self.compose(value)
        for old, new in [("\\", "\\\\"), ('"', '\\"'), ("\r", "\\r"), ("\n", "\\n"), ("\t", "\\t"),
                         ("\b", "\\b"), ("\f", "\\f")]:
            result = self.add("text.replace", output="JSON text", WFInput=text(result),
                              WFReplaceTextFind=old, WFReplaceTextReplace=new,
                              WFReplaceTextRegularExpression=False, WFReplaceTextCaseSensitive=True)
        return self.add("text.replace", output="JSON text", WFInput=text(result),
                        WFReplaceTextFind=r"[\x00-\x1f]", WFReplaceTextReplace=" ",
                        WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)

    def row_fields(self, file_var):
        dictionary = self.add("detect.dictionary", output="Record", WFInput=attachment(file_var))
        keys = ["sku", "costPrice", "sellingPrice", "productStatus", "stockStatus", "shopifyUrl", "submittedAt",
                "publishedAt", "lastStockUpdateAt", "operatorNotes", "weightGrams", "weightBasis", "weightSource", "material", "initialQuantity"]
        row = {key: self.field(dictionary, key) for key in keys}
        # Null/missing legacy values become the literal JSON null, never zero.
        grams = self.compose(row["weightGrams"])
        self.add("setvariable", WFVariableName="rowWeight", WFInput=attachment(self.literal("null")))
        present = self.if_(grams, IS_NOT, string="")
        self.add("setvariable", WFVariableName="rowWeight", WFInput=attachment(grams))
        self.end_if(present)
        row["weightGrams"] = self.compose(named("rowWeight"))
        return row

    def initial_quantity_json(self, row):
        quantity = self.compose(row.get("initialQuantity", ""))
        self.add("setvariable", WFVariableName="initialQuantityJson", WFInput=attachment(self.literal("")))
        present = self.if_(quantity, IS_NOT, string="")
        field = self.compose(',"initialQuantity":', quantity)
        self.add("setvariable", WFVariableName="initialQuantityJson", WFInput=attachment(field))
        self.end_if(present)
        return self.compose(named("initialQuantityJson"))

    def save_row(self, status_folder, lower, row):
        """row maps field names to a variable or literal string."""
        content = self.compose(
            '{"sku":"', row["sku"], '","costPrice":', row["costPrice"], ',"sellingPrice":', row["sellingPrice"],
            ',"productStatus":"', row["productStatus"], '","stockStatus":"', row["stockStatus"],
            '","shopifyUrl":"', row["shopifyUrl"], '","submittedAt":"', row["submittedAt"],
            '","publishedAt":"', row["publishedAt"], '","lastStockUpdateAt":"', row["lastStockUpdateAt"],
            '","operatorNotes":"', row["operatorNotes"], '","weightGrams":', row.get("weightGrams", "null"),
            ',"weightBasis":"', row.get("weightBasis", ""), '","weightSource":"', row.get("weightSource", "unknown"),
            '","material":"', self.json_string_content(row.get("material", "")), '"',
            self.initial_quantity_json(row), '}', output="Row")
        self.save(content, "register/", status_folder, "/", lower, ".json")

    def log(self, time_id, iso, lower, slug, sku, event, previous, new, source, notes=""):
        previous = self.compose(*previous) if isinstance(previous, tuple) else previous
        new = self.compose(*new) if isinstance(new, tuple) else new
        content = self.compose('{"timestamp":"', iso, '","sku":"', sku, '","eventType":"', event,
                               '","previousValue":"', previous, '","newValue":"', new, '","source":"', source,
                               '","notes":"', notes, '","writerBuild":', str(self.build), '}', output="Log entry")
        self.save(content, "log/", time_id, "-", lower, "-", slug, ".json")

    def find_row(self, lower):
        """Sets rowFile and rowStatus. The furthest status wins if a stale copy exists."""
        if self.quick:
            return quick_lookup.find_row(self, lower)
        empty = self.add("text.match", output="Empty row", text=text(""), WFMatchTextPattern=r"(?!)", WFMatchTextCaseSensitive=True)
        for variable in ("rowFile", "rowStatus"):
            self.add("setvariable", WFVariableName=variable, WFInput=attachment(empty))
        for status in STATUSES:
            found = self.lookup("register/" + status, lower, ".json")
            check = self.if_(found, HAS_VALUE)
            self.add("setvariable", WFVariableName="rowFile", WFInput=attachment(found))
            value = self.literal(status)
            self.add("setvariable", WFVariableName="rowStatus", WFInput=attachment(value))
            self.end_if(check)

    def require_row(self, lower, sku):
        self.find_row(lower)
        missing = self.if_(named("rowFile"), NO_VALUE)
        self.alert("Current row missing", "Do not submit this product again. Ask the operator to recover its interrupted submission.")
        self.stop()
        self.end_if(missing)
        row = self.row_fields(named("rowFile"))
        actual = self.compose(row["sku"])
        wrong = self.if_(actual, IS_NOT, string=text(sku))
        self.alert("SKU mismatch", "The selected record does not match this SKU. Nothing has been changed.")
        self.stop()
        self.end_if(wrong)
        return row

    def ask_weight(self, sku, current=None):
        code = self.compose(self.add("text.match", output="Weight category", text=text(sku),
                            WFMatchTextPattern=r"(?<=^PBS-)[A-Z]{3}", WFMatchTextCaseSensitive=True))
        self.add("setvariable", WFVariableName="suggestedWeight", WFInput=attachment(self.literal("")))
        for category, grams in WEIGHT_DEFAULTS.items():
            yes = self.if_(code, IS, string=category)
            self.add("setvariable", WFVariableName="suggestedWeight", WFInput=attachment(self.literal(str(grams))))
            self.end_if(yes)
        if current is not None:
            self.add("setvariable", WFVariableName="currentWeightDefault", WFInput=attachment(self.compose(current)))
            absent = self.if_(named("currentWeightDefault"), IS, string="null")
            self.add("setvariable", WFVariableName="currentWeightDefault", WFInput=attachment(self.literal("")))
            self.end_if(absent)
        default = named("suggestedWeight") if current is None else text(named("currentWeightDefault"))
        answer = self.ask(text(sku, " weight: item only, in grams (or e.g. 0.5 kg). The suggested category value is an estimate. Change it, or leave blank if unknown."), default=text(default) if current is None else default)
        cleaned = self.add("text.trimwhitespace", output="Weight entry", WFInput=text(answer))
        self.add("setvariable", WFVariableName="weightGrams", WFInput=attachment(self.literal("null")))
        self.add("setvariable", WFVariableName="weightBasis", WFInput=attachment(self.literal("")))
        self.add("setvariable", WFVariableName="weightSource", WFInput=attachment(self.literal("unknown")))
        known = self.if_(cleaned, IS_NOT, string="")
        valid = self.add("text.match", output="Valid weight", text=text(cleaned), WFMatchTextPattern=r"^[0-9]+(?:\.[0-9]+)?\s*(?:g|kg)?$", WFMatchTextCaseSensitive=False)
        bad = self.if_(valid, NO_VALUE)
        self.alert("Check the weight", "Use a positive weight such as 500, 500 g or 0.5 kg. Leave blank if unknown. Nothing has been saved.")
        self.stop()
        self.end_if(bad)
        number = self.add("text.match", output="Weight number", text=text(cleaned), WFMatchTextPattern=r"^[0-9]+(?:\.[0-9]+)?", WFMatchTextCaseSensitive=True)
        self.add("setvariable", WFVariableName="weightFactor", WFInput=attachment(self.literal("1")))
        kg = self.add("text.match", output="Kilograms", text=text(cleaned), WFMatchTextPattern=r"kg$", WFMatchTextCaseSensitive=False)
        convert = self.if_(kg, HAS_VALUE)
        self.add("setvariable", WFVariableName="weightFactor", WFInput=attachment(self.literal("1000")))
        self.end_if(convert)
        grams = self.add("calculateexpression", output="Grams", Input=text(number, "*", named("weightFactor")))
        json_number = self.add("text.replace", output="Weight JSON number", WFInput=text(grams), WFReplaceTextFind=r"[,\s]",
                               WFReplaceTextReplace="", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        self.add("setvariable", WFVariableName="weightGrams", WFInput=attachment(json_number))
        positive = self.if_(grams, GREATER, number=0)
        self.add("setvariable", WFVariableName="weightBasis", WFInput=attachment(self.literal("item_only")))
        self.add("setvariable", WFVariableName="weightSource", WFInput=attachment(self.literal("entered")))
        if current is None:
            same = self.if_(self.compose(named("weightGrams")), IS, string=text(named("suggestedWeight")))
            self.add("setvariable", WFVariableName="weightSource", WFInput=attachment(self.literal("category_estimate")))
            self.end_if(same)
        self.else_(positive)
        self.alert("Weight must be positive", "Leave the field blank if the weight is unknown. Nothing has been saved.")
        self.stop()
        self.end_if(positive)
        self.end_if(known)
        return {key: self.compose(named(key)) for key in ("weightGrams", "weightBasis", "weightSource")}

    def weight_summary(self, row):
        self.add("setvariable", WFVariableName="weightSummary", WFInput=attachment(self.literal("Unknown (optional)")))
        grams = self.compose(row.get("weightGrams", "null"))
        known = self.if_(grams, IS_NOT, string="null")
        present = self.if_(grams, IS_NOT, string="")
        self.add("setvariable", WFVariableName="weightSummary", WFInput=attachment(self.compose(grams, " g · item only")))
        source = self.compose(row.get("weightSource", "unknown"))
        estimated = self.if_(source, IS, string="category_estimate")
        self.add("setvariable", WFVariableName="weightSummary", WFInput=attachment(self.compose(grams, " g · category estimate")))
        self.end_if(estimated)
        self.end_if(present)
        self.end_if(known)
        return self.compose(named("weightSummary"))

    def ask_material(self, sku, current=""):
        answer = self.ask(text(sku, " fabric / material (optional). Enter what is known. For a two-piece salwar set, add a separate sentence such as ‘Set includes: top and bottom only’ or ‘Set includes: top and dupatta only’."),
                          default=text(current))
        cleaned = self.add("text.replace", output="Material entry", WFInput=text(answer),
                           WFReplaceTextFind=r"[\x00-\x1f\x7f]+", WFReplaceTextReplace=" ",
                           WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        return self.add("text.trimwhitespace", output="Fabric / material", WFInput=text(cleaned))

    def material_summary(self, row):
        material = self.compose(row.get("material", ""))
        self.add("setvariable", WFVariableName="materialSummary", WFInput=attachment(self.literal("Not provided")))
        present = self.if_(material, IS_NOT, string="")
        self.add("setvariable", WFVariableName="materialSummary", WFInput=attachment(material))
        self.end_if(present)
        return self.compose(named("materialSummary"))

    def correct_material(self, lower, row, actor):
        material = self.ask_material(row["sku"], current=row["material"])
        confirm = self.pick(text(row["sku"], "\nFabric / material: ", self.material_summary({"material": material}),
                                 "\nSave this change? Blank clears the previous value."), ["Save material", "Cancel"])
        cancelled = self.if_(confirm, IS, string="Cancel")
        self.stop()
        self.end_if(cancelled)
        current = self.require_row(lower, row["sku"])
        stale = self.if_(self.compose(current["submittedAt"]), IS_NOT, string=text(row["submittedAt"]))
        self.alert("Submission changed", "This SKU now belongs to another submission. No material change has been saved. Reopen the current product before correcting it.")
        self.stop()
        self.end_if(stale)
        iso, time_id = self.stamps()
        self.save_row(named("rowStatus"), lower, {**current, "material": material})
        self.log(time_id, iso, lower, "material-corrected", row["sku"], "MATERIAL_CORRECTED",
                 self.json_string_content(current["material"]), self.json_string_content(material), actor,
                 "Register material corrected; if listed, operator must update Shopify description and review title.")
        self.alert("Material corrected", "The current register is updated. If already listed, the operator must update the Shopify description and review its title. This shortcut does not change Shopify.")

    # Talking to the person
    def alert(self, title, *message):
        self.add("alert", WFAlertActionTitle=title, WFAlertActionMessage=text(*message), WFAlertActionCancelButtonShown=False)

    def stop(self):
        self.add("exit")

    def ask(self, prompt, kind="Text", default=None, decimals=True):
        params = {"WFAskActionPrompt": prompt, "WFInputType": kind}
        if kind == "Number":
            params.update(WFAskActionAllowsDecimalNumbers=decimals, WFAskActionAllowsNegativeNumbers=False)
        if default is not None:
            params["WFAskActionDefaultAnswer"] = default
        return self.add("ask", output="Answer", **params)

    def ask_category(self):
        """Returns the chosen category's code, and the same in lowercase."""
        choice = self.pick("Which category?", [f"{name} ({code})" for name, code in CATEGORIES])
        match = self.add("text.match", output="Code", text=text(choice), WFMatchTextPattern=r"[A-Z]{3}(?=\)$)", WFMatchTextCaseSensitive=True)
        code = self.compose(match, output="Code")
        return code, self.add("text.changecase", output="Code key", text=text(code), WFCaseType="lowercase")

    def next_number(self, code, lower):
        """The highest number used in a category, or its starting point in sku-start.json, plus 1, padded."""
        names = self.add("properties.files", output="Name", WFInput=attachment(self.list_folder("products")), WFContentItemPropertyName="Name")
        joined = self.add("text.combine", output="Names", text=attachment(names), WFTextSeparator="New Lines")
        used = self.add("text.match", output="Numbers", text=text(joined), WFMatchTextPattern=text("(?m)(?<=^pbs-", lower, "-)[0-9]+"), WFMatchTextCaseSensitive=True)
        self.add("appendvariable", WFVariableName="numbers", WFInput=attachment(used))
        retired = self.get("products/_retired")
        has_retired_folder = self.if_(retired, HAS_VALUE)
        names = self.add("properties.files", output="Retired names", WFInput=attachment(self.list_folder("products/_retired")),
                         WFContentItemPropertyName="Name")
        joined = self.add("text.combine", output="Retired names", text=attachment(names), WFTextSeparator="New Lines")
        used = self.add("text.match", output="Retired numbers", text=text(joined),
                        WFMatchTextPattern=text("(?m)(?<=^pbs-", lower, "-)[0-9]+"), WFMatchTextCaseSensitive=True)
        self.add("appendvariable", WFVariableName="numbers", WFInput=attachment(used))
        self.end_if(has_retired_folder)
        starts = self.add("detect.dictionary", output="Starts", WFInput=attachment(self.get("sku-start.json")))
        start = self.add("getvalueforkey", output="Start", WFInput=attachment(starts), WFGetDictionaryValueType="Value", WFDictionaryKey=text(code))
        check = self.if_(start, HAS_VALUE)
        self.add("appendvariable", WFVariableName="numbers", WFInput=attachment(start))
        self.else_(check)
        self.add("appendvariable", WFVariableName="numbers", WFInput=attachment(self.literal("0")))
        self.end_if(check)
        highest = self.add("statistics", output="Highest", Input=attachment(named("numbers")), WFStatisticsOperation="Maximum")
        following = self.add("calculateexpression", output="Next", Input=text(highest, "+1"))
        return self.add("text.replace", output="Next number", WFInput=text("00", following), WFReplaceTextFind=PAD_FIND,
                        WFReplaceTextReplace=PAD_REPLACE, WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)

    def category_sku(self, code, lower, answer):
        """Builds the SKU and its file key. The keypad drops leading zeros while typing, so numbers are padded here."""
        digits = self.add("text.trimwhitespace", output="Number", WFInput=text(answer))
        valid = self.add("text.match", output="Valid number", text=text(digits), WFMatchTextPattern=NUMBER_RULE, WFMatchTextCaseSensitive=True)
        check = self.if_(valid, NO_VALUE)
        self.alert("Please check the number", "Enter a whole number, 1 or more. Nothing has been saved. Please start again.")
        self.stop()
        self.end_if(check)
        number = self.add("text.replace", output="Padded number", WFInput=text("00", digits), WFReplaceTextFind=PAD_FIND,
                          WFReplaceTextReplace=PAD_REPLACE, WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        return self.compose("PBS-", code, "-", number, output="SKU"), self.compose("pbs-", lower, "-", number, output="SKU key")

    def ask_new_sku(self):
        """Category menu, then the next free number filled in, which can be changed."""
        code, lower = self.ask_category()
        self.require_new_product_category(code)
        suggested = self.next_number(code, lower)
        # Text, because iPhone's number keypad doesn't show a default answer.
        answer = self.ask(text(code, " number"), default=text(suggested))
        return self.category_sku(code, lower, answer)

    def require_new_product_category(self, code):
        """Read shared intake policy on each run, before numbering or any writes.

        Only New Product calls this: existing-product lookup, photos, labels and
        stock remain available for paused categories. Missing policy fails closed.
        """
        settings = self.add("detect.dictionary", output="Intake settings", WFInput=attachment(named("settingsFile")))
        policy = self.field(settings, "newProductCategories")
        absent = self.if_(self.compose(policy), IS, string="")
        self.alert("Category settings need review", "New Product category settings are missing. Ask the operator to restore them. Nothing has been saved.")
        self.stop()
        self.end_if(absent)
        state = self.compose(self.add("getvalueforkey", output="Category intake state", WFInput=attachment(policy),
                                     WFGetDictionaryValueType="Value", WFDictionaryKey=text(code)))
        valid = self.add("text.match", output="Valid intake state", text=text(state),
                         WFMatchTextPattern=r"^(enabled|paused)$", WFMatchTextCaseSensitive=True)
        missing = self.if_(valid, NO_VALUE)
        self.alert("Category settings need review", "New Product needs an enabled or paused setting for ", code,
                   ". Ask the operator to check shared settings. Nothing has been saved.")
        self.stop()
        self.end_if(missing)
        paused = self.if_(state, IS, string="paused")
        self.add("setvariable", WFVariableName="categoryPauseReason", WFInput=attachment(self.literal("Ask the operator when this category can reopen.")))
        reasons = self.field(settings, "newProductCategoryReasons")
        available = self.if_(self.compose(reasons), IS_NOT, string="")
        reason = self.add("getvalueforkey", output="Category pause reason", WFInput=attachment(reasons),
                          WFGetDictionaryValueType="Value", WFDictionaryKey=text(code))
        provided = self.if_(self.compose(reason), IS_NOT, string="")
        self.add("setvariable", WFVariableName="categoryPauseReason", WFInput=attachment(reason))
        self.end_if(provided)
        self.end_if(available)
        self.alert("New products paused", code, ": ", named("categoryPauseReason"),
                   "\nNew products in this category are paused. You can still browse existing products and manage their photos. Nothing has been saved.")
        self.stop()
        self.end_if(paused)

    def ask_existing_sku(self):
        """Category menu, then the product's number."""
        code, lower = self.ask_category()
        answer = self.ask(text(code, " number"), kind="Number", decimals=False)
        return self.category_sku(code, lower, answer)

    def ask_price(self, prompt):
        answer = self.ask(prompt, kind="Number")
        cleaned = self.add("text.replace", output="Price", WFInput=text(answer), WFReplaceTextFind=r"[,\s]",
                           WFReplaceTextReplace="", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        valid = self.add("text.match", output="Valid price", text=text(cleaned), WFMatchTextPattern=PRICE_RULE, WFMatchTextCaseSensitive=True)
        check = self.if_(valid, NO_VALUE)
        self.alert("Please check the price", "Enter a number in rupees, 0 or more. Nothing has been saved. Please start again.")
        self.stop()
        self.end_if(check)
        return cleaned

    def ask_quantity(self, prompt):
        answer = self.ask(prompt, default=text("1"))
        digits = self.add("text.trimwhitespace", output="Quantity entry", WFInput=text(answer))
        valid = self.add("text.match", output="Valid quantity", text=text(digits),
                         WFMatchTextPattern=NUMBER_RULE, WFMatchTextCaseSensitive=True)
        invalid = self.if_(valid, NO_VALUE)
        self.alert("Please check the quantity", "Enter a whole number, 1 or more. Nothing has been saved.")
        self.stop()
        self.end_if(invalid)
        return self.add("text.replace", output="Quantity", WFInput=text(digits), WFReplaceTextFind=r"^0+",
                        WFReplaceTextReplace="", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)

    def pick(self, prompt, options):
        """Asks a question and returns the answer. Branch on the answer with if_ afterwards, so
        a flow's steps read in one place rather than spread across menu cases."""
        group = self.menu(prompt, options)
        for option in options:
            self.case(group, option)
            self.literal(option, output="Choice")
        return self.end_menu(group)

    def choose(self, prompt, variable):
        return self.add("choosefromlist", output="Chosen", WFInput=attachment(named(variable)),
                        WFChooseFromListActionPrompt=prompt)

    def stop_if_empty(self, variable, title, message):
        count = self.add("count", output="Count", Input=attachment(named(variable)), WFCountType="Items")
        check = self.if_(count, IS, number=0)
        self.alert(title, message)
        self.stop()
        self.end_if(check)
        return count


def text_pair(cost, selling):
    """Previous or new prices, as one log value."""
    return ("cost ", cost, " selling ", selling)


def show_linked_photo(s, lower, *, explain_missing=True, submitted=None):
    if submitted is None:
        s.find_row(lower)
        submitted = s.row_fields(named("rowFile"))["submittedAt"]
    found = show_drive_gallery(s, lower, submitted=submitted)
    legacy = s.if_(found, IS, string="no")
    show_legacy_photo(s, lower, explain_missing=explain_missing)
    s.end_if(legacy)


def new_product(folder):
    s = Store("Periwinkle – New Product", folder, PURPLE, guard=True)
    sku, lower = s.ask_new_sku()
    retired_file = s.lookup("products", "_retired/", lower, ".json")
    retired = s.if_(retired_file, HAS_VALUE)
    s.alert("SKU retired", sku, " was retired. Start again with another number.")
    s.stop()
    s.end_if(retired)
    s.find_row(lower)
    existing = s.if_(named("rowFile"), HAS_VALUE)
    s.alert("This SKU has a current record", sku, ". Use Fix Product → Manage product photos to finish an interrupted photo save, or choose another number. Do not submit the same physical piece twice.")
    s.stop()
    s.end_if(existing)
    product = s.lookup("products", lower, ".json")
    orphan = s.if_(product, HAS_VALUE)
    s.alert("Submission needs recovery", "This SKU has a submission but no current row. Ask the operator to recover it before continuing. Nothing has been changed.")
    s.stop()
    s.end_if(orphan)
    cost = s.ask_price(text(sku, " cost price in ₹"))
    selling = s.ask_price(text(sku, " selling price in ₹"))
    weight = s.ask_weight(sku)
    material = s.ask_material(sku)
    quantity = s.ask_quantity(text(sku, " initial quantity of identical pieces"))
    photos = s.add("selectphoto", output="Photos", WFSelectMultiplePhotos=True)
    count = s.add("count", output="Photo count", Input=attachment(photos), WFCountType="Items")
    check = s.if_(count, IS, number=0)
    s.alert("No photos selected", "Nothing has been saved. Choose the complete gallery for one physical piece.")
    s.stop()
    s.end_if(check)
    s.add("previewdocument", WFInput=attachment(photos))
    confirmation = s.pick(text("SKU: ", sku, "\nCost: ₹", cost, "\nSelling: ₹", selling,
                          "\nWeight: ", s.weight_summary(weight),
                          "\nFabric / material: ", s.material_summary({"material": material}),
                          "\nInitial quantity: ", quantity,
                          "\nPhotos: ", count, "\nConfirm these photos show the product submitted under this SKU. Include its SKU label where possible."),
                          ["Save this product and gallery", "Cancel"])
    cancel = s.if_(confirmation, IS, string="Cancel")
    s.stop()
    s.end_if(cancel)
    iso, time_id = s.stamps()
    row = {"sku": sku, "costPrice": cost, "sellingPrice": selling, "productStatus": "NEW", "stockStatus": "IN_STOCK",
           "shopifyUrl": "", "submittedAt": iso, "publishedAt": "", "lastStockUpdateAt": "", "operatorNotes": "",
           "material": material, "initialQuantity": quantity, **weight}
    # Current row first. An interrupted asset copy remains recoverable in Fix Product.
    s.save_row("NEW", lower, row)
    s.log(time_id, iso, lower, "submitted", sku, "PRODUCT_SUBMITTED", "", "NEW", "client",
          s.compose("weightGrams=", weight["weightGrams"], "; basis=", weight["weightBasis"], "; source=", weight["weightSource"]))
    save_source_gallery(s, lower, sku, iso, photos, count)
    save_submission(s, lower, row, count)
    caption = s.compose("SKU: ", sku, "\nCOST PRICE: ₹", cost, "\nSELLING PRICE: ₹", selling,
                        "\nWEIGHT: ", s.weight_summary(weight), "\nFABRIC / MATERIAL: ", s.material_summary(row), "\nPHOTOS: ", count, output="Caption")
    s.add("setclipboard", WFInput=attachment(caption), WFLocalOnly=False)
    label = s.pick("Product and complete gallery saved in Drive. A caption is copied if you also want to post to the album.",
                   ["Prepare SKU label", "Finish for now", "Share a copy to album"])
    share = s.if_(label, IS, string="Share a copy to album")
    s.add("share", WFInput=attachment(photos))
    s.end_if(share)
    printing = s.if_(label, IS, string="Prepare SKU label")
    add_label_handoff(s, sku, selling)
    s.end_if(printing)
    return s


def print_product_label(folder):
    s = Store("Periwinkle – Print Product Label", folder, PURPLE, guard=True)
    sku, lower = s.ask_existing_sku()
    s.find_row(lower)
    missing = s.if_(named("rowFile"), NO_VALUE)
    s.alert("SKU not found", "Check the category and number. No product was created or changed.")
    s.stop()
    s.end_if(missing)
    row = s.row_fields(named("rowFile"))
    add_label_handoff(s, row["sku"], row["sellingPrice"])
    return s


def update_stock(folder):
    s = Store("Periwinkle – Update Stock", folder, PURPLE, guard=True)
    sku, lower = s.ask_existing_sku()
    row = s.require_row(lower, sku)
    pending_files = s.list_folder("stock-requests/PENDING")
    scan = s.each(pending_files)
    filename = s.add("properties.files", output="Pending filename", WFInput=attachment(REPEAT_ITEM), WFContentItemPropertyName="Name")
    valid = s.add("text.match", output="Request file", text=text(filename), WFMatchTextPattern=r"^[0-9]{14}-pbs-[a-z]{3}-[0-9]{3,}(?:\.json)?$", WFMatchTextCaseSensitive=True)
    usable = s.if_(valid, HAS_VALUE)
    pending = s.add("detect.dictionary", output="Pending request", WFInput=attachment(REPEAT_ITEM))
    pending_sku = s.compose(s.field(pending, "sku"))
    same = s.if_(pending_sku, IS, string=text(sku))
    s.alert("Stock request already pending", "This SKU already has a pending request. Ask the operator to complete or reject it before submitting another.")
    s.stop()
    s.end_if(same)
    s.end_if(usable)
    s.end_each(scan)
    known = s.add("gettext", output="Current stock", WFTextActionText=text(row["stockStatus"]))
    ADD = "Add stock to this SKU"
    action = s.pick(text(row["sku"], " · ₹", row["sellingPrice"], "\nPublication: ", named("rowStatus"), "\nStock on record: ", known,
                         "\n\nWhat needs updating?"), ["OUT_OF_STOCK", "IN_STOCK", ADD])
    add = s.if_(action, IS, string=ADD)
    not_live = s.if_(named("rowStatus"), IS_NOT, string="LIVE")
    s.alert("Product is not live", "Add stock is for an existing Shopify listing.")
    s.stop()
    s.end_if(not_live)
    quantity = s.ask_quantity(text("How many identical pieces are you adding to ", sku, "?"))
    s.add("setvariable", WFVariableName="addQuantity", WFInput=attachment(quantity))
    s.add("setvariable", WFVariableName="requestedStock", WFInput=attachment(s.literal("IN_STOCK")))
    s.else_(add)
    s.add("setvariable", WFVariableName="addQuantity", WFInput=attachment(s.literal("null")))
    s.add("setvariable", WFVariableName="requestedStock", WFInput=attachment(s.compose(action)))
    requested = s.compose(action)
    same = s.if_(requested, IS, string=text(known))
    again = s.pick(text("This SKU is already recorded as ", known, ". Submit a request anyway?"), ["Don't submit", "Submit anyway"])
    check = s.if_(again, IS, string="Don't submit")
    s.stop()
    s.end_if(check)
    s.end_if(same)
    s.end_if(add)

    requested = s.compose(named("requestedStock"))
    quantity = s.compose(named("addQuantity"))
    iso, time_id = s.stamps()
    request = s.compose('{"requestId":"', time_id, "-", lower, '","sku":"', row["sku"], '","requestedStockStatus":"', requested,
                        '","addQuantity":', quantity, ',"requestStatus":"PENDING","requestedAt":"', iso,
                        '","processedAt":"","operatorNotes":""}', output="Request")
    s.save(request, "stock-requests/PENDING/", time_id, "-", lower, ".json")
    s.log(time_id, iso, lower, "stock-requested", row["sku"], "STOCK_REQUESTED", known, requested, "client",
          s.compose("addQuantity=", quantity))
    s.alert("Done", "Stock update request submitted.")
    return s


def fix_product(folder):
    s = Store("Periwinkle – Fix Product", folder, PURPLE, guard=True)
    sku, lower = s.ask_existing_sku()
    row = s.require_row(lower, sku)
    action = s.pick(text(row["sku"], "\nCost: ₹", row["costPrice"], "\nSelling: ₹", row["sellingPrice"], "\n\nWhat needs fixing?"),
                    ["Manage product photos", "Finish legacy album linking", "Correct fabric / material", "Correct weight", "Correct the prices", "Wrong SKU: cancel this submission", "Leave it as it is"])
    photos = s.if_(action, IS, string="Finish legacy album linking")
    resolve_photo_reference(s, lower, allow_choose=True, notify=True)
    s.stop()
    s.end_if(photos)
    gallery = s.if_(action, IS, string="Manage product photos")
    manage_source_gallery(s, lower, row)
    s.stop()
    s.end_if(gallery)
    correcting_material = s.if_(action, IS, string="Correct fabric / material")
    s.correct_material(lower, row, "client")
    s.stop()
    s.end_if(correcting_material)

    started = s.if_(named("rowStatus"), IS_NOT, string="NEW")
    s.alert("Already being listed", "This product is ", named("rowStatus"), ", so its prices, weight or SKU can't be changed here. Please message the operator with the correction.")
    s.stop()
    s.end_if(started)

    correcting_weight = s.if_(action, IS, string="Correct weight")
    corrected = s.ask_weight(row["sku"], current=row["weightGrams"])
    iso, time_id = s.stamps()
    s.save_row(named("rowStatus"), lower, {**row, **corrected})
    s.log(time_id, iso, lower, "weight-corrected", row["sku"], "WEIGHT_CORRECTED", row["weightGrams"], corrected["weightGrams"], "client", s.compose("basis=", corrected["weightBasis"], "; source=", corrected["weightSource"]))
    s.alert("Weight corrected", "The current register has the new item-only weight. The operator must update Shopify if this product is already listed.")
    s.stop()
    s.end_if(correcting_weight)
    prices = s.if_(action, IS, string="Correct the prices")
    cost = s.ask_price("Correct cost price in ₹")
    selling = s.ask_price("Correct selling price in ₹")
    iso, time_id = s.stamps()
    caption = s.compose("SKU: ", row["sku"], "\nCOST PRICE: ₹", cost, "\nSELLING PRICE: ₹", selling,
                        "\nWEIGHT: ", s.weight_summary(row), "\nFABRIC / MATERIAL: ", s.material_summary(row), "\nCORRECTED VIA PERIWINKLE PRODUCT INTAKE", output="Caption")
    s.add("setclipboard", WFInput=attachment(caption), WFLocalOnly=False)
    s.save_row("NEW", lower, {**row, "costPrice": cost, "sellingPrice": selling})
    s.log(time_id, iso, lower, "price-corrected", row["sku"], "PRICE_CORRECTED",
          text_pair(row["costPrice"], row["sellingPrice"]), text_pair(cost, selling), "client")
    s.alert("Prices corrected", "The register now has the new prices, and a corrected caption is copied. To keep the album clear, add it as a new comment on the product's photo.")
    s.end_if(prices)

    cancel = s.if_(action, IS, string="Wrong SKU: cancel this submission")
    sure = s.pick(text("Cancel ", row["sku"], "? The SKU can then be used again."), ["Yes, cancel it", "No, keep it"])
    confirmed = s.if_(sure, IS, string="Yes, cancel it")
    iso, time_id = s.stamps()
    s.log(time_id, iso, lower, "cancelled", row["sku"], "SUBMISSION_CANCELLED", "NEW", "CANCELLED", "client")
    s.alert("Submission cancelled", "You can now submit the product again with the right SKU. Photos already in the album stay there until you delete them from the album.")
    s.archive(("register/", named("rowStatus")), lower, "register/_cancelled")
    s.archive(("products",), lower, "products/_cancelled")
    s.end_if(confirmed)
    s.end_if(cancel)
    return s


def register_product_details(s, lower):
    """Inspect a current row without changing records or recording activity."""
    s.find_row(lower)
    missing = s.if_(named("rowFile"), NO_VALUE)
    s.alert("Product not found", "No current register record exists for that category and number.")
    s.stop()
    s.end_if(missing)
    row = s.row_fields(named("rowFile"))
    show_linked_photo(s, lower, explain_missing=False)
    product_details(s, row)


def product_details(s, row):
    s.alert(text(row["sku"]), "Status: ", named("rowStatus"), "\nStock: ", row["stockStatus"],
            "\nCost: ₹", row["costPrice"], "\nSelling: ₹", row["sellingPrice"],
            "\nPhotos: ", named("galleryPhotoCount"), "\nCover: ", named("galleryCoverStatus"),
            "\nWeight: ", s.weight_summary(row),
            "\nFabric / material: ", s.material_summary(row),
            "\nSubmitted: ", row["submittedAt"], "\nPublished: ", row["publishedAt"],
            "\nStock updated: ", row["lastStockUpdateAt"], "\nShopify: ", row["shopifyUrl"],
            "\nNotes: ", row["operatorNotes"])
    COPY, LINK, PRINT, DONE = "Copy SKU", "Copy Shopify link", "Prepare SKU label", "Finish"
    PHOTO = "View or manage product photos" if s.quick else "Manage product photos"
    SPEED = "Copy speed check"
    action = s.pick("Product actions", [COPY, LINK, PRINT, PHOTO] + ([SPEED] if s.timed else []) + [DONE])
    if s.timed:
        branch = s.if_(action, IS, string=SPEED)
        s.add("setclipboard", WFInput=attachment(s.compose(named("speedCheck"))), WFLocalOnly=False)
        s.end_if(branch)
    branch = s.if_(action, IS, string=PHOTO)
    if s.quick:
        s.add("setvariable", WFVariableName="openPhotos", WFInput=attachment(s.literal("yes")))
    else:
        s.alert("Manage photos", "Use Client → Fix Product → Manage product photos, or Operator → Work on Product → View or manage product photos. Browsing does not change records.")
    s.end_if(branch)
    branch = s.if_(action, IS, string=COPY)
    s.add("setclipboard", WFInput=attachment(row["sku"]), WFLocalOnly=True)
    s.end_if(branch)
    branch = s.if_(action, IS, string=LINK)
    valid = s.add("text.match", output="Valid Shopify link", text=text(row["shopifyUrl"]),
                  WFMatchTextPattern=URL_RULE, WFMatchTextCaseSensitive=False)
    absent = s.if_(valid, NO_VALUE)
    s.alert("No product link yet", "The link is recorded when the product is listed." if s.quick else
            "Use Work on Product to record the Shopify link once the listing exists.")
    s.stop()
    s.end_if(absent)
    s.add("setclipboard", WFInput=attachment(row["shopifyUrl"]), WFLocalOnly=True)
    s.end_if(branch)
    branch = s.if_(action, IS, string=PRINT)
    add_label_handoff(s, row["sku"], row["sellingPrice"])
    s.end_if(branch)


def register_browser(s):
    """Filter file names first; only read the selected product's JSON."""
    status_filter = s.pick("Which product status?", ["All statuses"] + list(STATUS_LABELS.values()))
    category = s.pick("Which category?", ["All categories"] + [f"{label} ({code})" for label, code in CATEGORIES])
    code = s.add("text.match", output="Category code", text=text(category),
                 WFMatchTextPattern=r"[A-Z]{3}(?=\)$)", WFMatchTextCaseSensitive=True)
    code_lower = s.add("text.changecase", output="Category key", text=text(code), WFCaseType="lowercase")
    s.add("setvariable", WFVariableName="browserSeen", WFInput=attachment(s.literal("")))
    # Furthest status wins, matching find_row(). Mark seen before filtering so an
    # interrupted move cannot put an old copy back into a previous status list.
    for status in reversed(STATUSES):
        loop = s.each(s.list_folder("register/", status))
        filename = s.add("properties.files", output="Record name", WFInput=attachment(REPEAT_ITEM), WFContentItemPropertyName="Name")
        valid = s.add("text.match", output="Valid SKU filename", text=text(filename),
                      WFMatchTextPattern=r"^pbs-[a-z]{3}-[0-9]{3,}(?:\.json)?$", WFMatchTextCaseSensitive=True)
        usable = s.if_(valid, HAS_VALUE)
        key = s.add("text.replace", output="Product key", WFInput=text(filename), WFReplaceTextFind=r"\.json$",
                    WFReplaceTextReplace="", WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
        seen = s.add("text.match", output="Already listed", text=text(named("browserSeen")),
                     WFMatchTextPattern=text("(?m)^", key, "$"), WFMatchTextCaseSensitive=True)
        unseen = s.if_(seen, NO_VALUE)
        all_seen = s.compose(named("browserSeen"), "\n", key)
        s.add("setvariable", WFVariableName="browserSeen", WFInput=attachment(all_seen))
        s.add("setvariable", WFVariableName="browserInclude", WFInput=attachment(s.literal("no")))
        for allowed in ["All statuses", STATUS_LABELS[status]]:
            match = s.if_(status_filter, IS, string=allowed)
            s.add("setvariable", WFVariableName="browserInclude", WFInput=attachment(s.literal("yes")))
            s.end_if(match)
        included = s.if_(named("browserInclude"), IS, string="yes")
        category_match = s.add("text.match", output="Category match", text=text(key),
                               WFMatchTextPattern=text("^pbs-", code_lower, "-"), WFMatchTextCaseSensitive=True)
        all_categories = s.if_(category, IS, string="All categories")
        s.add("setvariable", WFVariableName="browserCategory", WFInput=attachment(s.literal("yes")))
        s.else_(all_categories)
        s.add("setvariable", WFVariableName="browserCategory", WFInput=attachment(category_match))
        s.end_if(all_categories)
        matches = s.if_(named("browserCategory"), HAS_VALUE)
        sku = s.add("text.changecase", output="SKU", text=text(key), WFCaseType="UPPERCASE")
        label = s.compose(sku, " · ", STATUS_LABELS[status])
        s.add("appendvariable", WFVariableName="browserChoices", WFInput=attachment(label))
        s.end_if(matches)
        s.end_if(included)
        s.end_if(unseen)
        s.end_if(usable)
        s.end_each(loop)
    s.stop_if_empty("browserChoices", "No matching products", "No current products match those filters. Try another status or category.")
    choice = s.choose("Choose a product", "browserChoices")
    sku = s.add("text.match", output="Selected SKU", text=text(choice),
                WFMatchTextPattern=r"^PBS-[A-Z]{3}-[0-9]{3,}", WFMatchTextCaseSensitive=True)
    lower = s.add("text.changecase", output="Selected key", text=text(sku), WFCaseType="lowercase")
    return lower


def show_register_snapshot(s, action):
    for label, filename, prefix in [("Cover index snapshot", r"visual-register(?:\.html)?", "visualIndex"),
                                    ("Problems snapshot", "problems", "problemIndex")]:
        branch = s.if_(action, IS, string=label)
        file, found = read_metadata_file(s, "views", s.literal(filename), prefix)
        yes = s.if_(found, IS, string="yes")
        s.add("previewdocument", WFInput=attachment(file))
        s.else_(yes)
        s.alert("Snapshot not generated yet", "The operator can refresh the visual register from current data. Browse products or Find a product reads the current register directly.")
        s.end_if(yes)
        s.end_if(branch)


def client_register(folder):
    """Client browsing/details; record changes remain in the explicit edit flows."""
    s = Store("Periwinkle – Client Register", folder, PURPLE, guard=True, preparation=True)
    action = s.pick(f"Register (build {BUILD})", ["Browse products", "Find a product", "Cover index snapshot", "Problems snapshot"])
    show_register_snapshot(s, action)
    browse = s.if_(action, IS, string="Browse products")
    register_product_details(s, register_browser(s))
    s.end_if(browse)
    find = s.if_(action, IS, string="Find a product")
    _, lower = s.ask_existing_sku()
    register_product_details(s, lower)
    s.end_if(find)
    return s


CLIENT = [new_product, update_stock, fix_product, print_product_label, client_register]
CLIENT_MENU = [("Register", client_register), ("New Product", new_product), ("Update Stock", update_stock),
               ("Fix Product", fix_product), ("Print Product Label", print_product_label)]
# Everything else the Operator once did is done by an agent: see docs/product-operations/build-29.md.
FIND, BROWSE, PHOTOS = "Find a product", "Browse products", "View or manage product photos"
OPERATOR_MENU = [FIND, BROWSE, PHOTOS]


def role_bundle(folder, role, color, operations):
    """Inline independent operations into one menu, with one account binding.

    There is no Run Shortcut dependency or enclosing repeat loop. Exactly one
    menu branch runs per invocation, so operation variables and Repeat Items keep
    their existing meaning. The modular builders remain the source of truth.
    """
    display_role = role + " Test" if BUILD_FIXTURE else role
    s = Store(f"Periwinkle - {display_role}", folder, color)
    revision = f" · Test {TEST_REVISION}" if BUILD_FIXTURE else ""
    menu = s.menu(f"Periwinkle - {display_role} (build {s.build}){revision}", [label for label, _ in operations])
    for label, builder in operations:
        child = builder(folder)
        if child.questions:
            raise ValueError("Bundled operations cannot have position-dependent import questions")
        root = child.actions[0]
        if root["WFWorkflowActionIdentifier"] != "is.workflow.actions.file":
            raise ValueError(f"{child.name}: expected its account folder binding first")
        old_root = root["WFWorkflowActionParameters"]["UUID"]

        def bind(value):
            if isinstance(value, dict):
                return {key: (s.root.output_uuid if key == "OutputUUID" and item == old_root else bind(item))
                        for key, item in value.items()}
            if isinstance(value, list):
                return [bind(item) for item in value]
            return value

        s.case(menu, label)
        s.actions.extend(bind(copy.deepcopy(child.actions[1:])))
        s.stop()
    s.end_menu(menu)
    return s


def client_bundle(folder):
    return role_bundle(folder, "Client", PURPLE, CLIENT_MENU)


def operator_bundle(folder):
    """One flow for all three choices: locate the row once, then show details, photos or both.

    Only photo management writes, and only to galleries. A single copy of each step
    keeps the shortcut small, so it also opens faster.
    """
    display_role = "Operator Test" if BUILD_FIXTURE else "Operator"
    s = Store(f"Periwinkle - {display_role}", folder, BLUE, preparation=True, quick=True, timed=TIMED)
    revision = f" · Test {TEST_REVISION}" if BUILD_FIXTURE else ""
    action = s.pick(f"Periwinkle - {display_role} (build {s.build}){revision}", OPERATOR_MENU)
    s.mark("started")
    s.begin()  # Before the questions, so it never adds to the wait after the SKU.
    s.mark("setup checked")

    browsing = s.if_(action, IS, string=BROWSE)
    chosen = quick_lookup.browse(s, CATEGORIES, STATUS_LABELS)
    s.add("setvariable", WFVariableName="productKey", WFInput=attachment(chosen))
    s.else_(browsing)
    _, entered = s.ask_existing_sku()
    s.add("setvariable", WFVariableName="productKey", WFInput=attachment(entered))
    s.mark("number entered")
    s.find_row(entered)
    s.end_if(browsing)
    s.mark("product found")
    missing = s.if_(named("rowFile"), NO_VALUE)
    s.alert("Product not found", "No current register record exists for that category and number.")
    s.stop()
    s.end_if(missing)
    lower = s.compose(named("productKey"))

    # The photos need only the submission date, so show them before reading the rest.
    details = s.if_(action, IS_NOT, string=PHOTOS)
    record = s.add("detect.dictionary", output="Photo identity", WFInput=attachment(named("rowFile")))
    show_linked_photo(s, lower, explain_missing=False, submitted=s.field(record, "submittedAt"))
    s.end_if(details)
    row = s.row_fields(named("rowFile"))

    s.add("setvariable", WFVariableName="openPhotos", WFInput=attachment(s.literal("yes")))
    details = s.if_(action, IS_NOT, string=PHOTOS)
    s.add("setvariable", WFVariableName="openPhotos", WFInput=attachment(s.literal("no")))
    product_details(s, row)
    s.end_if(details)

    photos = s.if_(named("openPhotos"), IS, string="yes")
    choice = s.pick(text(row["sku"], " photos"), ["View photos", "Manage product photos"])
    viewing = s.if_(choice, IS, string="View photos")
    show_linked_photo(s, lower, submitted=row["submittedAt"])
    s.else_(viewing)
    s.check_folders()
    manage_source_gallery(s, lower, row)
    s.end_if(viewing)
    s.end_if(photos)
    return s


BUNDLES = [client_bundle, operator_bundle]


def read_workflow(path):
    """Read a raw or Apple-signed shortcut for folder-reference/release checks."""
    data = open(path, "rb").read()
    if data[:6] == b"bplist":
        workflow = plistlib.loads(data)
    else:
        size = struct.unpack("<I", data[8:12])[0]
        chain = plistlib.loads(data[12:12 + size])["SigningCertificateChain"]
        with tempfile.TemporaryDirectory() as tmp:
            cert, pem, archive, out = (os.path.join(tmp, n) for n in ("leaf.der", "pub.pem", "out.aar", "x"))
            open(cert, "wb").write(chain[0])
            key = subprocess.run(["openssl", "x509", "-inform", "DER", "-in", cert, "-pubkey", "-noout"], capture_output=True, check=True).stdout
            open(pem, "wb").write(key)
            subprocess.run(["aea", "decrypt", "-i", path, "-o", archive, "-sign-pub", pem], check=True)
            os.mkdir(out)
            subprocess.run(["aa", "extract", "-i", archive, "-d", out], check=True)
            workflow = plistlib.load(open(os.path.join(out, "Shortcut.wflow"), "rb"))
    return workflow


def read_folder_reference(path):
    """Reads the folder reference out of a signed shortcut made on the iPhone."""
    return read_workflow(path)["WFWorkflowActions"][0]["WFWorkflowActionParameters"]["WFFolder"]


def main():
    global BUILD_FIXTURE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folderref")
    parser.add_argument("output")
    parser.add_argument("--role", choices=["client", "operator", "all"], default="all")
    parser.add_argument("--only", help="build only role bundles whose name contains this text")
    parser.add_argument("--fixture", action="store_true", help="build separately named Test copies, restricted to testing/build-22")
    args = parser.parse_args()
    BUILD_FIXTURE = args.fixture
    folder = read_folder_reference(args.folderref)
    if folder.get("filename") != ROOT_NAME:
        sys.exit(f"This build needs an account-specific reference to Periwinkle Operations. The old folder binding cannot be renamed or reused.")
    builders = {"client": [client_bundle], "operator": [operator_bundle], "all": BUNDLES}[args.role]
    os.makedirs(args.output, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for builder in builders:
            shortcut = builder(folder)
            if args.only and args.only.lower() not in shortcut.name.lower():
                continue
            raw = os.path.join(tmp, "raw.shortcut")
            shortcut.write(raw)
            # The file name becomes the shortcut's name on import.
            signed = os.path.join(args.output, shortcut.name + ".shortcut")
            # Apple's signing server sometimes answers 502 when called quickly in a row.
            for attempt in range(5):
                if subprocess.run(["shortcuts", "sign", "--mode", "anyone", "--input", raw, "--output", signed]).returncode == 0:
                    break
                time.sleep(10 * (attempt + 1))
            else:
                sys.exit(f"Signing failed: {shortcut.name}")
            print(f"{len(shortcut.actions):4d} actions  {signed}")
            time.sleep(5)


if __name__ == "__main__":
    main()
