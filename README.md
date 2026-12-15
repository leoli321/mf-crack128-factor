# mf-crack128-factor

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leoli321/mf-crack128-factor/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leoli321/mf-crack128-factor/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

A Python 3 solution for the make.fun **Crack 128 Big Numbers – Fastest Python Factorer** bounty: factor every number below 2^62 into its prime factors, fastest under the wall-time cap.

## Run

The grader runs `python3 -P -s main.py` in a sandbox with the input files under `/input/` and collects the results from `/output/`. `main.py` reads every `/input/<id>.in` (first line `N`, next `N` lines are values `X`, 2 ≤ X ≤ 4611686018427387903) and writes each `/output/<id>.out` with the prime factors of `X` in non-decreasing order, space-separated, one line per input value.

## How it works

- **Trial division** by all primes below 2048 strips the smooth part (including `2^61`, `3^39` and other powers of small primes).
- **Deterministic Miller-Rabin** with the seven bases proven to decide every number below 2^64 (2, 325, 9375, 28178, 450775, 9780504, 1795265022), so strong pseudoprimes and Carmichael numbers are never misclassified.
- **Pollard-Brent** (classical doubling-window form, one gcd per 128-step product) factors the remaining composites; the fixed constant schedule is rotated by `n mod 16` (deterministic per value) and each constant is step-capped before the next is tried.
- Standard library only (`math`, `os`, `sys`), fully deterministic: the two grading runs produce identical bytes.

Every remaining piece is verified prime or split by Brent before being emitted, so no leftover composite is ever written unverified.
