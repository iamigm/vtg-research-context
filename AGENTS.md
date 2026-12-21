# VTG experiment history policy

- This public repository records VTG experiments INCLUDING relevant conversation context: user requests and final assistant reports. Exclude unrelated chats, tool dumps, internal reasoning and routine operation logs.
- Group related research questions. Keep full benchmarks, pilots, input-order comparisons, attention measurements, sampling interventions and failure analyses distinct.
- Each run must link purpose, model/revision, dataset/cohort/sample count, settings, changes from parent runs, quantitative results, outputs, limitations, unfinished work and associated code.
- Preserve exact current code bytes with SHA-256 except for access information. Document any redactions separately. Do not claim current code is the historical executing revision without provenance. Preserve all lightweight research deliverables, including result tables. For large media, matrices or model artifacts, include only a few redistributable examples needed by the viewer. Do not publish credentials, signed URLs, full datasets, model checkpoints, raw trace collections, frame caches or unrelated topics.
- Distinguish source modification time from observation time; original report claims from direct verification; in-progress from completed; deleted/retired results from current evidence. Do not rerun experiments to document them.
- Important enduring workflow policy belongs in AGENTS.md; routine troubleshooting and collector administration do not belong in experiment history.
- Read EXPERIMENTS.md, EXPERIMENTS.json and linked reports at latest main. CURRENT.md/STATUS.json are experiment pointers/status only. Keep relevant conversations linked to experiment families; deleted or archived sources retain previous snapshots and are not actively tracked.
