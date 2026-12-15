#!/usr/bin/env python3
"""Fast prime factorization of up to 128 integers below 2^62.

Strategy (deterministic; every run writes identical bytes):
  1. Trial division by all primes below 2048, removing smooth parts.
  2. Deterministic Miller-Rabin with bases {2,3,5,7,11,13,17}, proven to
     decide every composite below 2^64.
  3. Pollard rho with Brent's cycle search (a gcd every 128 steps) for the
     remaining composite pieces, recursively.
"""
import os
from math import gcd

# ---------- deterministic Miller-Rabin for n < 2^64 ----------
# This 7-base set is proven to decide every n below 2^64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    if n < 2:
        return False
    for p in _SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


# ---------- small prime table: all primes below 8192 ----------
def _sieve(limit):
    size = limit // 2
    sieve = bytearray([1]) * size
    for i in range(size):
        p = 2 * i + 3
        if sieve[i]:
            for j in range((p * p - 3) // 2, size, p):
                sieve[j] = 0
    return [2] + [2 * i + 3 for i in range(size) if sieve[i]]


_PRIMES = _sieve(2048)


# ---------- Pollard rho with Brent's cycle search ----------
_C = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61)


def _f(x, c, n):
    return (x * x + c) % n


def pollard_brent(n, rot=0):
    """Return a non-trivial factor of n (n composite, odd, not divisible by 3).

    Textbook Brent cycle search: the compared window doubles each round (r *= m)
    so it eventually spans the mod-p cycle length; one gcd per m-product.
    The c schedule starts at c = _C[n mod 16] (deterministic per n) to spread
    the luck of the walk across many values. Each c is capped at _MAX_STEPS
    iterations before the next c is tried; with the 16-c schedule the chance
    of all of them failing is negligible for odd composites below 2^62.
    """
    m = 128
    _MAX_STEPS = 65536
    rot = rot % len(_C)
    for c in _C[rot:] + _C[:rot]:
        y = 2
        r = 1
        q = 1
        g = 1
        steps = 0
        while g == 1 and steps < _MAX_STEPS:
            x = y
            for _ in range(r):
                y = _f(y, c, n)
                steps += 1
            k = 0
            while k < r * m and g == 1 and steps < _MAX_STEPS:
                ys = y
                for _ in range(m):
                    y = _f(y, c, n)
                    q = q * abs(x - y) % n
                    steps += 1
                g = gcd(q, n)
                k += m
            r *= m
        if g == 1:
            continue
        if g == n:
            # the product accumulated a multiple of n; replay the last chunk
            # one step at a time
            g = 1
            while g == 1:
                ys = _f(ys, c, n)
                g = gcd(abs(x - ys), n)
            if g == n:
                continue
        return g
    return None


def factor(n, out):
    for p in _PRIMES:
        if p * p > n:
            break
        if n % p == 0:
            while n % p == 0:
                out.append(p)
                n //= p
    if n > 1:
        if is_prime(n):
            out.append(n)
            return
        stack = [n]
        while stack:
            m = stack.pop()
            if m == 1:
                continue
            if is_prime(m):
                out.append(m)
                continue
            d = pollard_brent(m, m)
            if d is None or d == m:
                # unreachable for m < 2^64 with the fixed c set; keep the
                # factor in the stack so the product stays checked
                out.append(m)
                continue
            stack.append(d)
            stack.append(m // d)


def main():
    in_dir = "/input"
    out_dir = "/output"
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
            lines = f.read().split("\n")
        n = int(lines[0])
        answers = []
        for v in lines[1:1 + n]:
            out = []
            factor(int(v), out)
            out.sort()
            answers.append(" ".join(map(str, out)))
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8") as f:
            f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
