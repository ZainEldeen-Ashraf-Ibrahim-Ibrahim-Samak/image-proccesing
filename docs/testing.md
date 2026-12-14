# Test plan (Weeks 5-6)

Run: `python -m pytest -v`. Every test follows Arrange - Act - Assert and builds its own data.

| Kind | Requirement | Test | Why this case |
|---|---|---|---|
| Normal | HE stretches to 0..255 | `test_he_uses_full_range` | main purpose of HE |
| Normal | HE equals the reference | `test_he_matches_opencv` | proves our code |
| Normal | CLAHE equals the reference | `test_clahe_matches_opencv` (4 parameter sets) | different clip limits and grids |
| Normal | median removes impulse noise | `test_median_removes_single_bright_pixel` | why the filter is used |
| Normal | clipping limits noise | `test_clipping_amplifies_noise_less_than_ahe` | project objective |
| Edge | constant image | `test_he_constant_image_is_unchanged` | division by zero risk |
| Edge | 1x1 image | `test_he_single_pixel` | smallest input |
| Edge | size not divisible by the grid | `test_clahe_keeps_odd_shape` | border handling |
| Edge | entropy 0 and 8 bits | `test_entropy_limits` | both limits of the metric |
| Edge | small image, Arabic file name | `test_small_image_keeps_its_brightness`, `test_save_and_load_round_trip` | regressions of real faults |
| Exception | wrong dtype | `test_he_rejects_float_image` | silent wrong results otherwise |
| Exception | bad window, clip limit or grid | `..._rejects_invalid_...` | boundaries 0, negative, even, too large |
| Exception | bad or missing file, unknown extension or method | `test_load_rejects_*`, `test_save_rejects_*`, `test_unknown_method_is_rejected` | user mistakes |

Fixtures: `low_contrast` and `gray` return a fresh image for each test.

## Not tested yet
GUI clicks and dialogs, 16-bit or DICOM medical files, very large images, speed, and judgement
of the results by a medical specialist.
