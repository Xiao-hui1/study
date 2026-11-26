import sys

sys.setrecursionlimit(1 << 20)

it = iter(map(int, sys.stdin.buffer.read().split()))


def get_primes(n):
    cnt = 0
    primes = []
    st = [False] * (n + 1)

    for i in range(2, n + 1):
        if not st[i]:
            primes.append(i)
            cnt += 1

        for j in range(cnt):
            if primes[j] * i > n:
                break
            st[primes[j] * i] = True
            if i % primes[j] == 0:
                break

    return primes


def solve():
    n = next(it)

    primes = get_primes(n)
    print(*primes)


if __name__ == "__main__":
    solve()
