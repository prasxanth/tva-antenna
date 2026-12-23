# Methodology

Validated improvements to HOW this research is conducted, not to the
research problem itself. General RSI principles (M1-M5: control for
confounds, flush stdout on long runs, require seeds+control, prefer
mechanistic explanations, etc.) carry over from the sibling project
`../sem-ai/METHODOLOGY.md` and are not re-derived here. Domain-specific
lessons for this circuit/signal-processing project are recorded below
as they're found.

## M1. Never compare two bandwidth (or similarly-named) metrics across
different measurement conventions without first checking they agree
on a case where they should be equal
V1's first run showed gated bandwidth exceeding the textbook Chu FBW
*formula* by a suspiciously constant ~8.9x at every single ka tested,
even at the longest/ungated gate (which should just reproduce the
static case). A constant ratio independent of the swept variable is
a strong signal of a definition mismatch (90%-power bandwidth vs. a
VSWR=2 half-power-ish convention), not a real effect. Fix: measure
the SAME metric on the SAME structure at its own natural/ungated
baseline, and compare everything else against THAT, rather than
against a differently-defined textbook formula value. General lesson:
before trusting a "beats the textbook limit" result, check whether
the textbook limit and your simulated quantity are even defined the
same way, using the regime where they should trivially agree.
