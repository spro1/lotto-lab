"""python3 pipeline/test_pipeline.py"""
import random

from evaluate import score
from fetch import parse_manual
from recommend import recommend
from strategies import STRATEGIES

rng = random.Random(1)
draws = [{"round": i, "numbers": sorted(rng.sample(range(1, 46), 6)), "bonus": 1} for i in range(1, 201)]

for name, f in STRATEGIES.items():
    p = f(draws, rng)
    assert len(set(p)) == 6 and all(1 <= n <= 45 for n in p) and p == sorted(p), name

picks = {"201": recommend(draws, {}, 201)}
assert len(picks["201"]["games"]) == 5
draws.append({"round": 201, "numbers": picks["201"]["strategies"]["무작위"], "bonus": 1})
s = score(draws, picks, {})
assert s["무작위"]["history"][0]["hits"] == 6
assert abs(sum(v["weight"] for v in s.values()) - 1) < 1e-9
assert max(s, key=lambda k: s[k]["weight"]) == "무작위"
assert score(draws, picks, s)["무작위"]["history"] == s["무작위"]["history"]  # 재실행해도 중복 채점 없음

assert parse_manual("1150,6,5,4,3,2,1,7")["numbers"] == [1, 2, 3, 4, 5, 6]
try:
    parse_manual("1150,1,1,2,3,4,5,6")
    raise AssertionError("중복 번호 통과됨")
except ValueError:
    pass
print("ok")
