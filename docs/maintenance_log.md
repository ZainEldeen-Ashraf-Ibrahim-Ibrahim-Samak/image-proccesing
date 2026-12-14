# Maintenance log (Week 1)

| Category | Change in this project | Risk of the change | How it was verified | Commit |
|---|---|---|---|---|
| Corrective | CLAHE darkened small images: an 8x8 grid left tiles of 13x13 pixels | results of large images could change | regression test failed first (brightness moved by 76 levels), passed after the fix; full suite | f894288 |
| Adaptive | Windows: images with Arabic names could not be read or written by `cv2.imread` | breaking the loading of normal paths | round-trip test with an English and an Arabic name | ea96afe |
| Perfective | "Compare all methods" button in the GUI | the table of a single method could break | GUI run; full suite | ce0ae13 |
| Preventive | the if-chain of methods became one table | a method could be lost or renamed | the parametrized tests run every method | b83c405 |

## Safe process used for the two faults
1. Understand the expected behaviour.
2. Reproduce the problem.
3. Write a test that fails.
4. Make a small fix on its own branch.
5. Run all tests (regression check).
6. Commit with a descriptive message and merge.
