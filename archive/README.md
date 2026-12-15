# Archive

Papers that are not in the [main list](../README.md) under the [selection and pruning policy](../PRUNING.md), one CSV per publication year (`<year>.csv`). Each row has the paper's README section, citations, the bar it was judged against (`threshold`) and the reason it is here:

- `below entry bar`: 3 years or older, with fewer than 80% of the median citations of same-topic papers from the same year; it returns when it reaches that bar;
- `below exit bar in 2 reviews in a row`: a former README paper below 50% of that median in two yearly reviews;
- `awaiting judgment`: under 3 years old, so not judged yet. Its code has not been checked;
- `no public code found`: passes on citations, but no public code was found. If you know of code, open a pull request that adds the `code` link and moves the paper to the README.

Rows that came from the README keep their verbatim line in the `line` column, so they can be moved back unchanged.
