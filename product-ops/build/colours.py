"""Items sold in several colours: one SKU per colour, joined by a shared colourGroup.

Each colour keeps its own record, photos, stock and label, so every other flow still
works on one SKU. An agent lists the SKUs that share a colourGroup as one Shopify
product. The group is named after its first SKU and the time it was saved, so a
cancelled SKU that is used again never joins the old group.
"""
from drive_galleries import show_drive_gallery
from operations_config import COLOUR_CATEGORIES, COLOUR_RULE, GROUP_RULE
from shortcutlib import IS, IS_NOT, NO_VALUE, attachment, named, text

NEW_ITEM, ANOTHER = "New item", "Another colour of an existing item"
SAME, CHANGE = "Same details", "Change them"
COPIED = ("costPrice", "sellingPrice", "weightGrams", "weightBasis", "weightSource", "material")


def remember(s, name, value):
    s.add("setvariable", WFVariableName=name, WFInput=attachment(value if not isinstance(value, str) else s.literal(value)))


def choose_item(s, code, lower):
    """Before numbering: is this a new item, or another colour of one already saved?

    Sets colourMode to "" (category without colours), "new" or "another".
    """
    for name in ("colourMode", "productColour", "colourGroup"):
        remember(s, name, "")
    for category in sorted(COLOUR_CATEGORIES):
        coloured = s.if_(code, IS, string=category)
        remember(s, "colourMode", "new")
        kind = s.pick("Is this a new item, or another colour of an existing item?", [NEW_ITEM, ANOTHER])
        another = s.if_(kind, IS, string=ANOTHER)
        remember(s, "colourMode", "another")
        choose_sibling(s, code, lower)
        s.end_if(another)
        s.end_if(coloured)


def choose_sibling(s, code, lower):
    """Find any saved colour of the item, show its photos, and keep what the new colour shares."""
    answer = s.ask(text("Which item? Enter the ", code, " number of any colour already saved"), kind="Number", decimals=False)
    sku, key = s.category_sku(code, lower, answer)
    s.find_row(key)
    missing = s.if_(named("rowFile"), NO_VALUE)
    s.alert("Item not found", "No current product has the SKU ", sku, ". Check the number on its label. Nothing has been saved.")
    s.stop()
    s.end_if(missing)
    row = s.row_fields(named("rowFile"))
    group = s.compose(row["colourGroup"])
    valid = s.add("text.match", output="Valid colour group", text=text(group), WFMatchTextPattern=GROUP_RULE, WFMatchTextCaseSensitive=True)
    invalid = s.if_(valid, NO_VALUE)
    s.alert("No colour recorded", sku, " was saved without a colour, so another colour can't be added to it here. Ask the operator. Nothing has been saved.")
    s.stop()
    s.end_if(invalid)
    show_drive_gallery(s, key, submitted=row["submittedAt"])
    same = s.pick(text(row["sku"], s.colour_line(row), "\nSelling: ₹", row["sellingPrice"], "\n\nIs the new colour the same item?"),
                  ["Yes, add another colour", "No, stop"])
    wrong = s.if_(same, IS, string="No, stop")
    s.stop()
    s.end_if(wrong)
    remember(s, "colourGroup", group)
    remember(s, "siblingSku", s.compose(row["sku"]))
    remember(s, "siblingColour", s.compose(row["colour"]))
    for field in COPIED:
        remember(s, "sibling_" + field, s.compose(row[field]))
    remember(s, "siblingWeightText", s.weight_summary(row))
    remember(s, "siblingMaterialText", s.material_summary(row))


def ask_colour(s, sku, *, default=None):
    """A required plain colour name; stops without saving if it can't be used."""
    answer = s.ask(text(sku, " colour, such as Red or Navy Blue"), default=default)
    colour = s.add("text.trimwhitespace", output="Colour", WFInput=text(answer))
    valid = s.add("text.match", output="Valid colour", text=text(colour), WFMatchTextPattern=COLOUR_RULE, WFMatchTextCaseSensitive=True)
    invalid = s.if_(valid, NO_VALUE)
    s.alert("Please check the colour", "Enter a colour name in English letters, such as Red, Navy Blue or Pink & Green. Nothing has been saved. Please start again.")
    s.stop()
    s.end_if(invalid)
    return colour


def ask_new_colour(s, sku):
    """Ask for the colour when the category uses one."""
    coloured = s.if_(named("colourMode"), IS_NOT, string="")
    colour = ask_colour(s, sku)
    another = s.if_(named("colourMode"), IS, string="another")
    entered, existing = (s.add("text.changecase", output="Colour key", text=text(value), WFCaseType="lowercase")
                         for value in (colour, named("siblingColour")))
    same = s.if_(entered, IS, string=text(existing))
    s.alert("Colour already saved", named("siblingSku"), " is already ", named("siblingColour"),
            ". To add more pieces of it, use Update Stock. Nothing has been saved.")
    s.stop()
    s.end_if(same)
    s.end_if(another)
    remember(s, "productColour", colour)
    s.end_if(coloured)


def ask_details(s, sku):
    """Prices, weight and material: asked for, or copied from the chosen colour."""
    remember(s, "detailsNeeded", "yes")
    another = s.if_(named("colourMode"), IS, string="another")
    choice = s.pick(text("Use the same details as ", named("siblingSku"), " for ", sku, "?\nCost: ₹", named("sibling_costPrice"),
                         "\nSelling: ₹", named("sibling_sellingPrice"), "\nWeight: ", named("siblingWeightText"),
                         "\nFabric / material: ", named("siblingMaterialText")), [SAME, CHANGE])
    copying = s.if_(choice, IS, string=SAME)
    remember(s, "detailsNeeded", "no")
    for field in COPIED:
        remember(s, field if field.startswith("weight") else "new_" + field, s.compose(named("sibling_" + field)))
    s.end_if(copying)
    s.end_if(another)

    needed = s.if_(named("detailsNeeded"), IS, string="yes")
    remember(s, "new_costPrice", s.ask_price(text(sku, " cost price in ₹")))
    remember(s, "new_sellingPrice", s.ask_price(text(sku, " selling price in ₹")))
    s.ask_weight(sku)  # Sets the weight variables.
    remember(s, "new_material", s.ask_material(sku))
    s.end_if(needed)
    weight = {key: s.compose(named(key)) for key in ("weightGrams", "weightBasis", "weightSource")}
    return *(s.compose(named("new_" + field)) for field in ("costPrice", "sellingPrice", "material")), weight


def group_for(s, sku, time_id):
    """The chosen item's group, or a new one that only this submission can have."""
    first = s.if_(named("colourMode"), IS, string="new")
    remember(s, "colourGroup", s.compose(sku, "-", time_id))
    s.end_if(first)
    return s.compose(named("colourGroup"))


def sibling_line(s):
    """Shown on the last screen before saving."""
    remember(s, "siblingLine", "")
    another = s.if_(named("colourMode"), IS, string="another")
    remember(s, "siblingLine", s.compose("\nAnother colour of: ", named("siblingSku"), " (", named("siblingColour"), ")"))
    s.end_if(another)
    return s.compose(named("siblingLine"))
