# VTG experiment history policy

- This public repository records VTG experiments INCLUDING relevant conversation context: user requests and final assistant reports. Exclude unrelated chats, tool dumps, internal reasoning and routine operation logs.
- Group related research questions. Keep full benchmarks, pilots, input-order comparisons, attention measurements, sampling interventions and failure analyses distinct.
- Each run must link purpose, model/revision, dataset/cohort/sample count, settings, changes from parent runs, quantitative results, outputs, limitations, unfinished work and associated code.
- Preserve exact current code bytes with SHA-256 except for access information. Document any redactions separately. Do not claim current code is the historical executing revision without provenance. Preserve all lightweight research deliverables, including result tables. For large media, matrices or model artifacts, include only a few redistributable examples needed by the viewer. Do not publish credentials, signed URLs, full datasets, model checkpoints, raw trace collections (except the verified rollout_tree described below), frame caches or unrelated topics.
- Distinguish source modification time from observation time; original report claims from direct verification; in-progress from completed; deleted/retired results from current evidence. Do not rerun experiments to document them.
- Important enduring workflow policy belongs in AGENTS.md; routine troubleshooting and collector administration do not belong in experiment history.
- Read EXPERIMENTS.md, EXPERIMENTS.json and linked reports in the verified second parent of latest main. CURRENT.md/STATUS.json are experiment pointers/status only. Keep relevant conversations linked to experiment families; deleted or archived sources retain previous snapshots and are not actively tracked.

## Single main history

- Publish just main. Its tree uses the backed-up paths relative to the web IDE home. Pair each report PDF with its original Markdown in the same directory. Retain compressed tables beside their source paths. The sole additional directory is retired/.
- The first parent preserves the previous IDE tree. The second parent, also marked by VTG-Package in the commit message, contains this complete distribution and its metadata. Verify that pair and every mapped blob before publication. Keep the second parent unchanged for retirement-only commits. Never publish an intermediate snapshot ref.
- For each confirmed retirement, preserve the last reviewed public code blob under retired/YYYY-MM-DD/<original path>. Record the reason, evidence, date basis (KST), commit, path and blob in the dated README and update the index. Exclude renames, shared dependencies and output-only deletion. Never infer intent just from a missing path.
- The collector and Qwen deployment adapter live in iamigm/local-ai-studio under deploy/. No desktop backup is required.

## Experiment results

- Classify outputs by what they record, independent of file type, name or size. Preserve complete query-level predictions, references, candidate sets, scores, budgets, decisions, verification and evaluation data and aggregate results. Do not sample these records. Except for canonical tree probabilities, preserve lossless numeric precision, source identity and the mapping between samples and conditions. Split or compress when needed.
- For mixed outputs preserve the measured results separately from video, model tensors, feature vectors, caches, execution traces, and private information. Do not copy arbitrary binary payloads or credentials. Record unrecognized formats or incomplete sources for review. Never pass off extracted report aggregates as raw measurements.
- Check the paired package's supplement/outcomes.json along with EXPERIMENTS.json. Entries map each extra outcome to the visible IDE path, registered blob path, kind, uncompressed or stored file byte count and SHA-256 of the stored bytes. Report derived and independently verified values separately.

## Integrated backup

- Keep one public history on `iamigm/vtg-research-context` main. Preserve the curated README, docs, examples, research supplements, archived conversation snapshots and licenses across collections.
- Register new VTG series under the existing experiment families, a named `vtg-*` project, or a project with a `.vtg-experiment` marker. Put results under `results/` and run artifacts under `artifacts/runs/`. Keep reports, code, small settings, metrics and result tables. Restore compressed CSVs with `python3 supplement/restore_csv.py DEST`. Verify both the table manifest and `supplement/SHA256SUMS`. Keep prior copies separate from current evidence.
- See [the archive rules](docs/backup.md) for paths, transfer limits and validation. For new interactive pages provide at most two representative, rights-cleared examples per family. Test them offline, with no service or credentials. Never include full media collections or model weights. Mark missing or unapproved examples as pending.
- Scrub access parameters before publication. Keep original and public digests distinct whenever bytes differ. Do not infer historical execution revisions from current code.

- Rebuild managed experiment files and portable links from the verified current source set. Remove stale generated copies from the current tree only after confirmed source removal or verified replacement. Keep Git history. If access, integrity or source completeness is uncertain, preserve the last good version and flag the gap. Do not resurrect retired results from snapshots. Include every lightweight linked result and all required report figures. Use small working examples for large assets and distinguish summaries from native interactive pages.

## Zero-shot rollout trees

Publish every completed input directory under experiments/zero-shot/artifacts/common/rollout_tree/ exactly as stored, with the reader and builder. Use the precision in input.json. Keep four significant digits for legacy trees. For the validated baseline_precision_9 transition keep all nine significant digits for FP32 round trips. Match the previous file hashes, query identities and candidate paths before replacing the same input. Keep all other measurements at source precision. Split files above 90,000,000 bytes on query boundaries on the server first (.001.jsonl.xz, .002.jsonl.xz). Verify the final producer receipt, input hashes, append history, all query keys, node counts and file hashes before a single publication. Reuse unchanged Git blobs.

For the same input append to its tree first. Store candidate order and token paths in each experiment without duplicate probabilities. Use a separate folder for a new input. Keep different-input results, predictions, IoU, scores, selections, costs, tables, viewer/report dependencies and per-experiment presentation files. Retain server originals and Git history. Record each verified substitution and date in the tree README.

Mirror the server layout under both artifacts/runs/ and results/. Search methods live in search/, greedy attribution in attribution/, oracle switches in intervention/, and sampling and tree construction in rollout/. Keep the shared tree in artifacts/common/rollout_tree/ and its implementation in _lib/rollout_tree/. Publish completed result records before reports and viewers.
