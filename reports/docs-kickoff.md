Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tested how far a near-eye gaze model can go with public data and one 16 GB GPU. Its results sit in one long `report.md` and in about twenty worker reports under `reports/`, ordered by when the work happened. A reader who wants one experiment or one topic has to dig. This task gives the repo a `README.md` and a `docs/` folder that present the same results by experiment and by topic. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `CLAUDE.md`, `research.md`, and `report.md` in full, then every report under `reports/phase0/` to `reports/phase4/` except the `evidence/` folders and the files that end in `-kickoff.md` or `brief.md`. Before you write, read these two skills and follow them: `/home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/technical-writing/SKILL.md` and `/home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/unslop/SKILL.md`.

You may write only `README.md` and files under `docs/`. Do not edit `docs/kickoff.md`. Another worker is finishing Phase 5 and edits `near_gaze/transfer.py`, `tests/test_transfer.py`, `configs/transfer_*`, and `reports/phase5/device-transfer.md`. Do not touch those, `report.md`, or anything under `reports/`. Do not commit, do not use the GPU, and run no experiment.

Language: write the prose in Korean, as `report.md` does, in the plain declarative style of `report.md`. Keep file names, code, commands, and config keys in English.

What to write:
- `README.md`. What the project asks, the answer to each of its three questions in a few lines, one table of the headline numbers, the license warning that `report.md` opens with, how to set up and run (the commands in `CLAUDE.md` and the reports), the layout of the repo, and where to read more.
- `docs/README.md`. The index: one line per page, grouped as below.
- `docs/experiments/`. One page per experiment, numbered in the order a reader should meet them: the supervised baseline, the synthetic-only baseline, the matched-render pilot, the head-count curve, the MPFB2 multi-head pilot, the eye-geometry test, the teacher adaptation, the student distillation, and the device transfer. Each page has the same sections: the question, the setup (data, model, split, what was fixed before the run), the result table, what it means, what was checked and by whom, the command that reruns it, and links to its report under `reports/` and its run folders.
- `docs/topics/`. One page per topic that cuts across experiments: the data and weights with their licenses and the operator's decisions, the gaze convention and the cache format, the evaluation rules (subject split, metrics, calibration as a separate condition, seeds), the gap between synthetic and real images (what was tried in order, what each attempt ruled out, and what stays open), the head and eye asset survey, and the compute record (one table row per experiment with batch size, peak VRAM, training time, GPU sharing, and seed count, which `research.md` section 8 asks for).

Phase 5 is not finished. Write `docs/experiments/09-device-transfer.md` with the question and the setup from `reports/phase5/device-transfer-kickoff.md`, and a result section that says the experiment is running. The coordinator fills it in. Leave question 3 in `README.md` marked as open in the same way.

Rules for the content:
- Add no claim and no number of your own. Every number comes from `report.md` or a report under `reports/`, with a relative link to that source next to the table or the paragraph. When two sources disagree, use `report.md`, and list the disagreement in your final message.
- Keep each source's labels: a number after per-user calibration stays a separate condition, a validation-subject number is never placed in a test-subject column, and a statement the source marks as inferred or not checked stays marked.
- State which result depends on which unlicensed or non-commercial asset, as the sources do.
- Do not copy long passages. A page states the result and links to the report for the evidence.

Done when: the files exist, every relative link in `README.md` and under `docs/` resolves to a file in the repo, and `python3 scripts/check_phase0.py README.md docs/README.md` exits 0. Show the command you used for the link check. A non-zero exit means the task is not done. Your final message is short: `PASS`, `ISSUES`, or `BLOCKED`, the list of files, and at most ten lines on what the coordinator must know.
