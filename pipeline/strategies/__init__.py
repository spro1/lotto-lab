"""추천 전략. 각 전략은 (과거 회차 목록, rng) → 정렬된 번호 6개."""
NUMS = range(1, 46)


def weighted_pick(weights, rng, k=6):
    """weights: {번호: 가중치}, 비복원 가중 추출."""
    pool = dict(weights)
    out = []
    for _ in range(k):
        n = rng.choices(list(pool), weights=list(pool.values()))[0]
        out.append(n)
        del pool[n]
    return sorted(out)


def frequency(draws, rng, recent=100):
    w = {n: 1 for n in NUMS}
    for d in draws[-recent:]:
        for n in d["numbers"]:
            w[n] += 1
    return weighted_pick(w, rng)


def overdue(draws, rng):
    last = {n: 0 for n in NUMS}
    for i, d in enumerate(draws, 1):
        for n in d["numbers"]:
            last[n] = i
    return weighted_pick({n: len(draws) - last[n] + 1 for n in NUMS}, rng)


def _until(ok, rng, tries=10000):
    for _ in range(tries):
        p = sorted(rng.sample(NUMS, 6))
        if ok(p):
            return p
    return p


def balanced(draws, rng):
    def ok(p):
        odd = sum(n % 2 for n in p)
        bands = len({(n - 1) // 10 for n in p})
        return 2 <= odd <= 4 and 100 <= sum(p) <= 175 and bands >= 3
    return _until(ok, rng)


def unpopular(draws, rng):
    def ok(p):
        consecutive = any(b - a == 1 for a, b in zip(p, p[1:]))
        multiples = any(all(n % m == 0 for n in p) for m in (2, 3, 5, 7))
        return sum(n <= 31 for n in p) <= 3 and not consecutive and not multiples
    return _until(ok, rng)


def random_pick(draws, rng):
    return sorted(rng.sample(NUMS, 6))


STRATEGIES = {
    "빈도형": frequency,
    "미출현형": overdue,
    "균형형": balanced,
    "비인기형": unpopular,
    "무작위": random_pick,
}
