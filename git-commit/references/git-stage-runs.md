# git-stage-runs

Bundled script at `scripts/git-stage-runs` in this skill's directory. Stages part of one modified file when its changes belong to different commits. Needs only `python3` and `git`.

A **run** is one `@@` block of `git diff -U0`: a maximal stretch of adjacent changed lines. Runs are the unit of selection; the script cannot split a run.

## Loop

1. List the runs: `<skill-dir>/scripts/git-stage-runs <path>`. Each run prints as `[i] -old,len +new,len` followed by its `-` and `+` lines.
2. Stage the runs for this commit: `<skill-dir>/scripts/git-stage-runs <path> 0,2,5`. Other runs stay unstaged; the worktree is never touched.
3. Read `git diff --cached` before committing, then commit with plain `git commit`.
4. List again before the next commit: indexes renumber once the index moves.

## Guarantees

- Runs are spliced into the index blob by index-side line numbers, so an unselected run never shifts a selected one. Patch-based tools (`git-hunk` 0.1.3) misplace insertions exactly there, with exit code 0.
- After staging, the script checks that staged plus unstaged changes still add up to the full diff. On a mismatch it restores the file's index entry and exits 1.

## When a run mixes two commits

Isolate in the worktree: copy the file aside, edit the worktree copy down to the lines for this commit, stage with the script or `git add`, then restore the copy. The restored lines show up as unstaged.

## Outside its scope

Added, deleted, renamed, binary, conflicted, and clean-filtered (LFS, `autocrlf`) files exit with an error or need plain `git add`, which suits them: they have no partial form.

## Testing a change to the script

`python3 -I <skill-dir>/scripts/test_git_stage_runs.py [cases]` runs randomized cases (duplicate lines, CRLF, missing final newline) against oracles independent of the splice logic. Takes about 2 s per case.
