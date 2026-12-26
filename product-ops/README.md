# Product operations build scripts

Generates and signs two self-contained Apple Shortcuts: **Periwinkle - Operator**
and **Periwinkle - Client**. The Client's first menu
lists its operations; the Operator's lists its three actions.
Modular Python builders remain the source of truth; no helper shortcuts need installation. The docs are in
[docs/product-operations/](../docs/product-operations/README.md), and
[building-and-signing.md](../docs/product-operations/building-and-signing.md) covers these
scripts.

`local/` holds signed shortcuts and folder references. They contain personal iCloud IDs, and
this repo is public, so git ignores that folder.

The complete rebuild sources are `build/build.py`, `build/shortcutlib.py` and
`build/label_printing.py`, `build/photo_links.py`, `build/drive_galleries.py` and
`build/quick_lookup.py`. New Product and Print Product Label include the
NIIMBOT PDF handoff. `build/stage_client_release.py` copies only the signed, client-account-bound Client
bundle to a versioned shared iCloud folder, with installation instructions and a
hash manifest. See the [release instructions](../docs/product-operations/building-and-signing.md#package-the-clients-file).

[Recovery](../docs/product-operations/recovery.md) documents the complete folder
layout, metadata restoration and rebuilding account references after deletion.
