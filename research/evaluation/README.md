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
