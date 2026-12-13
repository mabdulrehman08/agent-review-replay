# Agent review replay

Replay a fixed human-review budget on labeled agent runs. Compare score-ranked review with reviewing the oldest runs first. Inspect overall failure recall, per-workflow recall, and the IDs of missed failures.

## Run locally

Requires Python 3.10 or newer. Uses only the standard library.

```sh
python review.py sample.csv --budget 0.375
python -B -m unittest -v
```

The sample is synthetic. With three of eight runs available for review, risk ranking catches three of four failures and FIFO catches one of four. Risk ranking still misses the only returns failure. The per-workflow output makes that gap visible.

## Replay your own data

Export CSV with one row per run, in chronological order. Include a unique `run_id`, a `risk` score from 0 to 1, a `failed` label (0 or 1), and a `workflow` name. Use scores captured before review and independent failure labels for the full evaluation set. Set the review budget as a fraction. The replay rounds the number of slots down, breaks score ties by ID, and returns null recall for workflows with zero labeled failures.

This offline demo was inspired by [Latent's review queues](https://runlatent.ai/). It consumes scores from a CSV and requires no API access. The sample illustrates queue behavior and carries no claims about model performance.
