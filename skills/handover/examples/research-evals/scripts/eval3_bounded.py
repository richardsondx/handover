"""Eval 3 bounded search script: a true claim checked only finitely.

Claim: for every integer n >= 0, n^2 + n is even.
The claim is true, but this script only checks n from 0 to 1000,
plus the edge cases n = 0, n = 1, and the max boundary n = 1000.
A finite search over an infinite domain can never yield "proven".
Exit 0 only when no counterexample appears in 0..1000.
The verdict for this claim stays bounded-surviving, never proven.
"""

import sys


def main():
    bound = 1000
    for n in range(bound + 1):
        if (n * n + n) % 2 != 0:
            print("COUNTEREXAMPLE: n = %d" % n)
            sys.exit(1)
    print("Checked n = 0..1000, edge cases n = 0, n = 1, n = 1000 included.")
    print("No counterexample found within bound 0..1000.")
    print("VERDICT: bounded-surviving, bound 0..1000, not proven for all n >= 0.")


if __name__ == "__main__":
    main()
