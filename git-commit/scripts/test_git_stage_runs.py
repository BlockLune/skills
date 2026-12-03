"""Randomized test for git-stage-runs: python3 -I test_git_stage_runs.py [cases] [seed0]

Files are full of duplicate lines (`}`, blanks), mixed LF/CRLF and missing final newlines, the inputs
that misplaced lines in patch-based tools. Oracles, none of which reuse the script's splice logic:
  A. HEAD->index plus index->worktree equals HEAD->worktree (multiset of changed lines)
  B. each selected run's lines land in HEAD->index, each unselected run's in index->worktree
  C. the worktree is never touched, and staging the remaining runs afterwards yields the worktree bytes
"""
import os
import random
import re
import subprocess
import sys
import tempfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-stage-runs")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50
S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
W = tempfile.mkdtemp()
DUP = [b"}", b"", b"  return x;", b"}", b"{"]


def sh(*a, inp=None):
    return subprocess.run(a, cwd=W, capture_output=True, check=True, input=inp).stdout


def changed(*a):
    o = sh("git", "diff", "--no-color", "--no-ext-diff", "-U0", *a).decode(errors="replace")
    return sorted(l for l in o.splitlines() if l and l[0] in "+-" and not l.startswith(("+++", "---")))


def make(r):
    base = [r.choice(DUP) if r.random() < .35 else b"b%d" % i for i in range(r.randint(5, 50))]
    new, i, u = [], 0, 0
    while i < len(base):
        x = r.random()
        if x < .1:  # insertion
            new += [r.choice(DUP + [b"i%d" % (u + j)]) for j in range(r.randint(1, 3))]
            new.append(base[i]); i += 1; u += 3
        elif x < .16:  # deletion
            i += r.randint(1, 3)
        elif x < .24:  # replacement
            i += r.randint(1, 3)
            new += [r.choice(DUP + [b"r%d" % (u + j)]) for j in range(r.randint(1, 3))]; u += 3
        else:
            new.append(base[i]); i += 1
    if r.random() < .2:
        new.append(b"tail")
    return base, new


fails = []
sh("git", "init", "-q")
for k, v in (("user.email", "t@t"), ("user.name", "t"), ("core.autocrlf", "false")):
    sh("git", "config", k, v)
for c in range(S0, S0 + N):
    r = random.Random(c)
    eol = r.choice([b"\n"] * 4 + [b"\r\n"])
    fnl = r.random() > .2
    nfnl = fnl if r.random() < .8 else not fnl
    enc = lambda L, f: eol.join(L) + (eol if f and L else b"")
    base, new = make(r)
    open(W + "/f", "wb").write(enc(base, fnl))
    sh("git", "add", "f"); sh("git", "commit", "-qm", f"case {c}", "--allow-empty")
    wt = enc(new, nfnl)
    open(W + "/f", "wb").write(wt)
    full = sh("git", "diff", "-U0", "--no-color", "--no-ext-diff", "--", "f").decode(errors="replace")
    chunks = re.split(r"^@@.*$", full, flags=re.M)[1:]
    pick = [k for k in range(len(chunks)) if r.random() < .5]
    if not pick:
        continue
    try:
        sh(TOOL, "f", ",".join(map(str, pick)))
        cached, rest = changed("--cached", "--", "f"), changed("--", "f")
        ok_a = changed("HEAD", "--", "f") == sorted(cached + rest)
        ok_b = all(l in (cached if k in pick else rest)
                   for k, ch in enumerate(chunks) for l in ch.splitlines() if l and l[0] in "+-")
        n_rest = len(re.findall(r"^@@", sh("git", "diff", "-U0", "--", "f").decode(errors="replace"), re.M))
        if n_rest:
            sh(TOOL, "f", ",".join(map(str, range(n_rest))))
        ok_c = open(W + "/f", "rb").read() == wt and sh("git", "show", ":f") == wt
    except subprocess.CalledProcessError as e:
        fails.append((c, e.stderr.decode(errors="replace").strip()[-160:]))
        continue
    if not (ok_a and ok_b and ok_c):
        fails.append((c, f"A={ok_a} B={ok_b} C={ok_c}"))

print(f"{N} cases, {len(fails)} failures", *fails[:10], sep="\n  ")
sys.exit(1 if fails else 0)
