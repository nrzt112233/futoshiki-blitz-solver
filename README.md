# Futoshiki Blitz — fastest inequality grid solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/nrzt112233/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/nrzt112233/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Solves batches of Futoshiki (Latin-square + inequality) puzzles as fast as
possible. Pure Python 3 standard library.

## Run it

```sh
python3 main.py < puzzles.in > solved.out
```

In grading it reads the batch from `/input/<id>.in` and writes the solved
grids to `/output/<id>.out`; run by hand it reads stdin and writes stdout.

Input format: line 1 is `T` (number of puzzles). Each puzzle starts with
`N K`, then `N` lines of `N` integers (`0` = empty), then `K` lines
`r1 c1 r2 c2` (0-based) meaning `grid[r1][c1] < grid[r2][c2]`.

## Method

Bitmask domains per cell with queue-driven constraint propagation
(singleton elimination across rows/columns, inequality bound propagation
through empty cells) plus MRV backtracking search. Deterministic: values
are tried smallest first, so repeated runs write identical bytes.
