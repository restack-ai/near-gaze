Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: `README.md` and `docs/` present the near-gaze results by experiment and by topic. Two follow-up experiments finished after those pages were written, so the pages now lag behind `report.md`. Bring them up to date.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/docs-kickoff.md` first. Its rules for language, sources, labels, images, links, and what you may write apply unchanged, except that Phase 5 is finished and no other worker is running. Then read the section "후속 시험" of `report.md`, `reports/followup/label-scale.md`, and `reports/followup/appearance-gap.md`, and the existing pages `docs/README.md`, `docs/topics/synthetic-real-gap.md`, `docs/topics/evaluation-rules.md`, `docs/topics/data-and-licenses.md`, `docs/topics/compute.md`, and one experiment page for the format.

What to change:
- Add `docs/experiments/10-label-scale.md` and `docs/experiments/11-appearance-gap.md` in the format of the other experiment pages.
- Update `docs/topics/synthetic-real-gap.md`: the list of what was tried and what each attempt ruled out, the two-way compression, the cap of about 0.85 and 0.83 on the VRGaze label gain, and the conclusion that the label-free synthetic path is closed. Keep what `report.md` marks as inferred marked.
- Update `docs/topics/evaluation-rules.md` or `docs/topics/gaze-and-cache.md`, whichever holds the label convention, with the tangent-grid finding and the fact that the adapter is unchanged.
- Add both experiments to `docs/topics/compute.md`, `docs/README.md`, and the parts of `README.md` that they change.
- Copy `reports/followup/label-scale-k.png` and `reports/followup/appearance-gap-look.jpg` into `docs/images/` and embed them with captions under the image rules. The second shows real VRGaze frames, which have no license.

Done when: every relative link in `README.md` and under `docs/` resolves, every "mean ± SD" value in those files appears in `report.md` or a report under `reports/`, and `python3 scripts/check_phase0.py README.md docs/README.md` exits 0. Show the commands. Do not commit. Your final message is short: `PASS`, `ISSUES`, or `BLOCKED`, the files you changed, and any place where two sources disagree.
