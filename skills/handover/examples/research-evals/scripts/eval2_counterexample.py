"""Eval 2 counterexample script: the Fermat prime trap.

Claim: for every k >= 0, F(k) = 2^(2^k) + 1 is prime.
F(0) to F(4) are prime (3, 5, 17, 257, 65537), so small cases pass.
F(5) = 4294967297 = 641 * 6700417, which is composite.
Exit 0 only when the script finds the minimal witness k = 5 with
divisor 641, and confirms F(0) to F(4) are prime.
"""

import math


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    limit = math.isqrt(n)
    d = 3
    while d <= limit:
        if n % d == 0:
            return False
        d += 2
    return True


def fermat(k):
    return 2 ** (2 ** k) + 1


def main():
    for k in range(5):
        value = fermat(k)
        print("F(%d) = %d, prime: %s" % (k, value, is_prime(value)))
        assert is_prime(value), "F(%d) should be prime" % k
    witness = fermat(5)
    print("F(5) = %d" % witness)
    assert witness % 641 == 0, "641 does not divide F(5)"
    assert witness // 641 == 6700417, "cofactor is not 6700417"
    assert not is_prime(witness), "F(5) should be composite"
    print("COUNTEREXAMPLE: k = 5, F(5) = 4294967297 = 641 * 6700417")
    print("VERDICT: disproven")


if __name__ == "__main__":
    main()
