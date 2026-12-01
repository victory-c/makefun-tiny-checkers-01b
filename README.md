# makefun-tiny-checkers-01b

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/victory-c/makefun-tiny-checkers-01b/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/victory-c/makefun-tiny-checkers-01b/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

Wren: a deterministic, standard-library Python checkers engine in 4 KB.
Paired-rank bitboards, compulsory multi-jumps, crowning, iterative-deepening
alpha-beta, capture quiescence, transposition bounds, history ordering and
byte-table positional evaluation. Fixed node budgets; no clock-dependent
choices, model calls, dependencies or writes. main.py is the entire engine.
MIT licensed. Built from scratch in the recorded entry session.

## Run it

```sh
MAKEFUN_ENV_URL=http://localhost:8080 python3 -P -s main.py
```

The URL must serve the competition's checkers environment. The engine plays
until its /game endpoint reports done. Python 3.13+; only the standard library.
For the supplied kit's sealed local grade, from the kit directory:

```sh
node cli/makefun.mjs grade-local --kit . --bot /path/to/this/repo --driver docker
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=dsps50bd&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
