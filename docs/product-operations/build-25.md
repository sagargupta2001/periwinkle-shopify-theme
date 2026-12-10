# Build 25 typed string conditions

**Superseded by [build 27](build-27.md):** Client material correction now works
for started/LIVE products too. NEW-only material instructions below describe
the earlier release. Use build 27 for installation and acceptance.

**Next replacement: [build 26](build-26.md)** includes this fix and retains the
cover when adding reference photos. Use that installer for the combined retest.

10 December 2026. The client reported an iPhone error when selecting
Fix Product → Correct fabric / material: “Please choose a value for each
parameter in this action.” The editor showed `If rowStatus is not` with its
comparison value missing. The generated source contains `NEW`; the screenshot
matches the earlier iOS import/type-inference failure for untyped conditions.

`rowStatus` is a named variable initialized with an empty Match result and later
assigned Text. The generator previously passed that named variable directly to
If. Build 25 materializes named-variable string predicates through an explicit
Text action, giving the importer a stable string type. Presence tests on files
and numeric comparisons retain their original types. The fix also covers the
same class of named string guard elsewhere in both bundles.

The earlier regression check only caught direct untyped dictionary outputs;
named variables escaped it. The strengthened graph test now covers them and
checks that file-presence predicates are not coerced. Material execution tests
still verify creation/correction/clearing for NEW and no client writes for
IN_PROGRESS, READY_TO_PUBLISH or LIVE. The full suite passes **151 tests**.
Native iPhone import and this correction flow still require a retest.

## Installation and retest

Replace the installed shortcuts with build 25 from the existing locations:

- Client: **Periwinkle Operations → Shortcut Exchange → Ready to Install →
  Periwinkle - Client.shortcut**. Open in Files and choose Replace.
- Sagar: **Periwinkle Install - Sagar**; replace Client and Operator.

The first menu must show build 25. On a genuinely NEW product, choose
Fix Product → Correct fabric / material, enter/clear the value and confirm.
Verify Register shows it and no price/stock/photos/status changed. Cancel a
second correction and confirm nothing saves. For a started/live product, Client
must show Already being listed; use Operator → Work on Product → Correct fabric
/ material for an authorized correction to those products.

The reported error occurs before the material write. No real product correction
is performed as part of this generator repair. Build 24's shared category policy
is retained: SAR/MIN/RED paused, SKZ/DUP/HOM/HFR/JEW enabled. Existing records,
galleries, SKU starts and settings need no reset. Prior installers are privately
backed up; signed graph/binding and staged hash evidence is under ignored
`product-ops/local/releases/build-25`.

Keep the current shared minimum during replacement. After all phone writers are
confirmed updated, use **25** as the minimum so older buggy writers cannot run.
Signed files and automated passes are not proof of native iPhone acceptance.
