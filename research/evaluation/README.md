# Scientific Evaluation

Store metric implementations, leakage checks, paired comparisons, uncertainty evaluation, and reproducibility logic here.

The development-only `context_withholding.py` helper and
`research.pipelines.run_context_withholding` runner implement the bounded,
previously consumed validation diagnostic. See
[the December 3 report](../../docs/reports/context-withholding-exploratory-2026-12-03.md)
for the frozen protocol, population, observed errors/coverage and reproduction
guard. Private predictions and subject metadata stay in ignored evaluation
artifacts. This is separate from new-profile training and untouched confirmation;
it never promotes an app model or recalibrates an interval.

`data_qualification.py` and `python -m scripts.research.qualify_context_data`
bind candidate metadata to retained source-wide intake aggregates before any
fresh-role admission. See the [qualification decision](../../docs/reports/context-data-qualification-2026-12-03.md).
An unselected ID is not proof of historical non-access; this audit does not load
raw measurements, create subject roles, train models or grant app capabilities.
