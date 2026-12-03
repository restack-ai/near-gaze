Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

The poteto-mode skill is at /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/SKILL.md.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Its recipe starts from labeled synthetic images. The only commercially clean renderer the project can use has a single head model, so the project needs to know what a single head costs. You own one measurement that answers it: how the error on unseen synthetic heads grows as the number of training heads falls.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/phase1/brief.md` in full first. Its contract, shared-resource rules, code rules, and evidence rules apply to you, with the changes that this kickoff names. Then read `reports/phase2/synthetic-baseline.md`, in particular "Decisions" and the open question on the head count, and `reports/phase1/train-eval.md`.

Your slice is `head-count`. You own the harness files now. You may edit only these files:
- `near_gaze/train.py`, `near_gaze/evaluate.py`, `near_gaze/splits.py`
- config files under `configs/` that start with `riteyes_heads_`
- `tests/test_train.py`, `tests/test_splits.py`
- `reports/phase2/head-count.md`

Do not change what any existing config means. `configs/vrgaze_supervised.toml` and the `configs/riteyes_*.toml` files must give the same results as before. Prove it with the existing tests.

The data: `data/cache/rit-eyes/s-general` holds 48,000 single-eye renders, 24 synthetic heads with 2,000 frames each. The Phase 2 primary run trains on 20 heads, holds out heads 7, 12, 15, and 18 for the epoch choice, and reaches 3.9 to 4.1 degrees frame p50 on those 4 heads.

GPU rule, which replaces the brief's rule for you: you may use the GPU. Until about 22:40 local time the supervised baseline is training on it, and another worker may render on it. Share it. Do not stop another process. Say next to every timing number that the GPU was shared.

What to do:
1. Let a config name how many heads train, with a seeded draw of which ones. The harness cannot do this yet.
2. Train on 1, 2, 5, 10, and 20 heads and report the error on the same 4 held-out heads. Draw a different set of heads for each of at least 3 seeds, so that the result does not rest on one lucky head. Keep the number of optimizer steps the same across head counts, so that a run with fewer heads is not also a shorter run, and say how you did it.
3. The held-out heads now serve as the test set, so they must not also choose the epoch. Hold out further heads for the epoch choice, or use the last epoch, and say which and why.
4. Write down what you expect before the first run. Then report the curve as a table with the mean and the standard deviation over seeds, and say what limits the one-head number.
5. State what the curve does and does not tell the project. It measures unseen synthetic heads, not real eyes.

Each run takes a few minutes. Finish as the brief says, with your report at `reports/phase2/head-count.md`.
