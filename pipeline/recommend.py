"""다음 회차 추천 생성. 모든 전략이 한 게임씩 채점용으로 내고, 공개 5게임은 가중치로 전략을 고른다."""
import random

from common import load, save
from strategies import STRATEGIES

GAMES = 5


def recommend(draws, scores, seed):
    rng = random.Random(seed)  # 회차별 고정 시드라 재실행해도 같은 추천
    per = {name: f(draws, rng) for name, f in STRATEGIES.items()}
    names = list(STRATEGIES)
    weights = [scores.get(n, {}).get("weight", 1) for n in names]
    games = []
    for name in rng.choices(names, weights=weights, k=GAMES):
        nums = per[name] if not any(g["numbers"] == per[name] for g in games) else STRATEGIES[name](draws, rng)
        games.append({"strategy": name, "numbers": nums})
    return {"strategies": per, "games": games}


if __name__ == "__main__":
    draws, picks = load("draws.json"), load("picks.json")
    nxt = str(draws[-1]["round"] + 1)
    if nxt in picks:
        print(f"{nxt}회 추천 이미 있음")
    else:
        picks[nxt] = recommend(draws, load("scores.json"), int(nxt))
        save("picks.json", picks)
        print(f"{nxt}회 추천 생성")
