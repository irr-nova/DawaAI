# Accessibility Presentation Recommendation Experiment

## Task

Select a visual presentation mode from a patient's accessibility feedback.
The experiment concerns visual layout only; it must not recommend medication
changes or infer dosage, frequency, or medication timing.

## Inputs and target

- `icon_visibility`: `clear`, `too_small`, or `unclear`
- `layout_difficulty`: `comfortable`, `too_crowded`, or `difficult_to_follow`
- Target: `final_selected_mode` (`standard`, `large-icons`, or `simplified`)

These are prototype presentation preferences, not clinically validated
recommendations. Patients must always be able to override the suggested mode.

## Baseline

The current deterministic baseline maps crowded or difficult layouts to
`simplified`; otherwise `too_small` maps to `large-icons`; clear and comfortable
feedback maps to `standard`; remaining unclear feedback maps to `simplified`.
No Adaption model has been trained, and no training results are claimed.

## Data and evaluation plan

Any initial dataset should be synthetic and clearly labeled as such. Synthetic
labels may reflect the rule used to create them, so they cannot establish real
patient preferences, comprehension, or clinical benefit. Do not mix records from
the same participant or source across data splits when such grouping exists.

Keep training and test data separate. Choose model settings using training data
(and a separate validation set if available); reserve test data for final
comparison. Compare any eventual Adaption model with the deterministic baseline
on the same held-out examples. Report:

- Accuracy.
- Per-class precision and recall.
- Invalid-output rate (predictions outside the allowed modes divided by all
  attempted predictions).

Report dataset size, class balance, split method, and uncertainty with metrics.
Do not claim improved comprehension or clinical outcomes without actual
user-centered usability evidence.
