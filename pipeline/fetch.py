"""최신 회차 당첨번호 수집. 동행복권 공식만 쓰고, 실패하면 그대로 실패(→ 워크플로가 이슈 생성)."""
import json
import os
import sys
import time
import urllib.request

from common import load, save

UA = {"User-Agent": "Mozilla/5.0"}
URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd={}"
_seen = {}  # 한 응답에 앞뒤 10개 회차가 같이 오므로, 백필 때 같은 구간을 다시 요청하지 않음


def parse(x):
    ymd = x["ltRflYmd"]
    return {"round": x["ltEpsd"], "date": f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}",
            "numbers": sorted(x[f"tm{i}WnNo"] for i in range(1, 7)), "bonus": x["bnsWnNo"]}


def fetch(n):
    """회차 n 결과. 추첨 전이면 None, 접속·형식 오류는 예외."""
    # 2025 개편 이후 엔드포인트. 예전 common.do?method=getLottoNumber는 홈으로 302 리다이렉트됨
    if n not in _seen:
        if _seen:
            time.sleep(0.5)  # 백필 때만 여러 번 요청하므로 간격을 둠
        req = urllib.request.Request(URL.format(n), headers=UA)
        with urllib.request.urlopen(req, timeout=15) as r:
            for x in json.loads(r.read().decode("utf-8"))["data"]["list"]:
                _seen[x["ltEpsd"]] = parse(x)
    return _seen.get(n)  # 추첨 전이면 빈 목록이라 None


def parse_manual(s):
    """'1150,1,2,3,4,5,6,7' → 회차, 번호 6개, 보너스."""
    v = [int(x) for x in s.replace(" ", "").split(",")]
    if len(v) != 8 or len(set(v[1:])) != 7 or not all(1 <= x <= 45 for x in v[1:]):
        raise ValueError("형식: 회차,번호1..번호6,보너스 (1~45, 중복 없음)")
    return {"round": v[0], "date": "", "numbers": sorted(v[1:7]), "bonus": v[7]}


def main():
    draws = load("draws.json")
    have = {d["round"] for d in draws}
    if os.environ.get("MANUAL"):
        d = parse_manual(os.environ["MANUAL"])
        if d["round"] in have:
            print(f"{d['round']}회 이미 있음")
            return
        draws.append(d)
    else:
        n = max(have, default=0) + 1
        while (d := fetch(n)) is not None:  # 평소엔 요청 1번, draws.json이 비었을 때만 백필
            draws.append(d)
            n += 1
    draws.sort(key=lambda d: d["round"])
    save("draws.json", draws)
    print(f"{len(draws) - len(have)}개 회차 추가, 최신 {draws[-1]['round'] if draws else '-'}회")
    if not draws:
        sys.exit("수집된 회차 없음")


if __name__ == "__main__":
    main()
