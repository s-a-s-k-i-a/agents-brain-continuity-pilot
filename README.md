# Agents Brain synthetic continuity pilot

[Read the paper](paper/agents-brain.pdf) by Saskia Teichmann, isla Studio Teichmann.

This research artifact contains the synthetic evaluation of the three continuity dimensions. `benchmark/` is the frozen initial batch. `benchmark-followup/` is the independently frozen exploratory follow-up. Both use the same synthetic document-review cases and retain every planned attempt. The manifest contains the gold answers for scoring. They were excluded from the prompts.

## Recompute the published counts

Run `python3 scripts/rescore.py` from a checkout. It takes less than a second on the development machine and uses the Python standard library. The wrapper calls the original scorers in a temporary directory, verifies the frozen runner and protocol hashes, and checks that every planned attempt has exactly one receipt. It prints a JSON object with both batch summaries, per-attempt outcomes, and counts across batches.

| Paper location | Evidence in `results/continuity_pilot.json` |
| --- | --- |
| Abstract and design | `batches.*.design` and `batches.*.counts` |
| Table 2 | `batches.initial.summary` and `batches.followup.summary` |
| Results text | `batches.*.counts`, `batches.*.outcomes`, and `across_batches` |
| CLI and model identifiers | `batches.*.design` and the corresponding frozen manifest and normalized receipts |

`osaudit.toml` audits the manuscript sources against that result. The result's provenance records the inputs and command for the offline rescoring performed during artifact preparation. It timestamps that rescoring as a separate operation. The original CLI runs are documented by their frozen manifests and normalized receipts. The available receipts contain structured model answers and failure statuses. Arbitrary CLI diagnostics and the models' unparseable text are absent. The historical field observations in the paper rely on separate private evidence.

## Repeat inference separately

Copy the sources and a batch manifest into a separate directory without receipts, then run `python3 pilot.py run` from that batch directory using authorized Codex and Claude Code CLI access. Exact launch settings, protocols, input order, and CLI versions are recorded. Provider changes and model sampling can produce different outputs. The documented offline recomputation uses no provider access and leaves the original artifact intact.

## Licenses

The preparation, runner, and scoring code (`benchmark/pilot.py`, `benchmark-followup/pilot.py`, and `scripts/rescore.py`) is available under the [MIT License](LICENSE).

The synthetic study data is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), to the extent that the author holds the relevant rights. This covers the manifests, synthetic prompts and gold answers, normalized receipts, and derived results. Credit Saskia Teichmann and link to this repository when reusing the dataset.

The paper and its LaTeX sources have separate publication rights. The licenses above specify the terms for the code and study data.
