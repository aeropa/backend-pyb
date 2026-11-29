import csv


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def main():
    primes = [n for n in range(1, 101) if is_prime(n)]
    with open("primes.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "prime"])
        writer.writerows((i, p) for i, p in enumerate(primes, start=1))
    print(primes)


if __name__ == "__main__":
    main()
