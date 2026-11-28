"""지난 추천 채점 + 전략별 가중치 갱신(지수 가중). 채점 안 된 회차만 처리하므로 재실행해도 안전."""
from common import load, save
from strategies import STRATEGIES

ALPHA = 0.1  # 최근 성적 반영 비율
FLOOR = 0.05  # 가중치가 0이 되어 전략이 영영 안 뽑히는 것 방지


def score(draws, picks, scores):
    winning = {d["round"]: set(d["numbers"]) for d in draws}
    for name in STRATEGIES:
        scores.setdefault(name, {"ema": 0.8, "weight": 1 / len(STRATEGIES), "history": []})
    for rnd in sorted(picks, key=int):
        if int(rnd) not in winning:
            continue
        for name, nums in picks[rnd]["strategies"].items():
            s = scores[name]
            if any(h["round"] == int(rnd) for h in s["history"]):
                continue
            hits = len(winning[int(rnd)] & set(nums))
            s["history"].append({"round": int(rnd), "hits": hits, "weight": round(s["weight"], 4)})
            s["ema"] = (1 - ALPHA) * s["ema"] + ALPHA * hits
    total = sum(max(s["ema"], FLOOR) for s in scores.values())
    for s in scores.values():
        s["weight"] = max(s["ema"], FLOOR) / total
    return scores


if __name__ == "__main__":
    save("scores.json", score(load("draws.json"), load("picks.json"), load("scores.json")))
