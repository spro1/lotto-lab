<div align="center">

# 🎱 lotto-lab

**매주 스스로 채점하고 스스로 가중치를 바꾸는 로또 6/45 통계 실험실**

서버 없이, 비용 없이. GitHub Actions가 매주 당첨번호를 수집해 전략들을 채점하고,<br>
GitHub Pages가 다음 회차 추천과 "전략 vs 무작위" 성적표를 보여 줍니다.

[![weekly](https://github.com/spro1/lotto-lab/actions/workflows/weekly.yml/badge.svg)](https://github.com/spro1/lotto-lab/actions/workflows/weekly.yml)
[![Pages](https://img.shields.io/badge/demo-GitHub%20Pages-2ea44f?logo=github)](https://spro1.github.io/lotto-lab/)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)

[**라이브 페이지**](https://spro1.github.io/lotto-lab/) · [동작 방식](#️-동작-방식) · [전략](#-전략) · [직접 돌려 보기](#-직접-돌려-보기)

</div>

> [!IMPORTANT]
> 추첨은 매회 독립이라 **어떤 알고리즘도 1등 확률(1/8,145,060)을 높이지 못합니다.**
> 이 프로젝트는 그 사실을 성적표로 직접 확인하는 실험이자, 번호 고르는 재미를 위한 도구입니다.

## ✨ 특징

- **완전 자동** — 매주 토요일 21:30(KST) 수집 → 채점 → 가중치 갱신 → 추천 → 배포
- **자체 업데이트 앙상블** — 5개 전략이 경쟁하고, 최근 성적에 따라 가중치가 지수 가중으로 바뀜
- **정직한 성적표** — 모든 전략의 누적 적중을 무작위 대조군과 나란히 공개
- **공식 데이터만** — 동행복권에 주 1회 요청, 실패하면 이슈로 알림
- **의존성 0** — 파이썬 표준 라이브러리와 HTML 한 장

## ⚙️ 동작 방식

```mermaid
flowchart LR
    A[⏰ 토 21:30 KST<br>GitHub Actions] --> B[fetch.py<br>당첨번호 수집]
    B --> C[evaluate.py<br>지난 추천 채점<br>가중치 갱신]
    C --> D[recommend.py<br>다음 회차 5게임]
    D --> E[(data/*.json<br>커밋)]
    E --> F[🌐 GitHub Pages]
    B -. 실패 .-> G[🔔 이슈 자동 생성]
```

1. **수집** — 동행복권에서 새 회차를 가져와 `draws.json`에 추가합니다. 아직 추첨 전이면 아무것도 하지 않습니다.
2. **채점** — 지난주 각 전략이 낸 번호가 몇 개 맞았는지 기록합니다.
3. **가중치 갱신** — 적중 수의 지수이동평균(α=0.1)에 비례해 가중치를 다시 나눕니다. 어떤 전략도 5% 밑으로 떨어지지 않습니다.
4. **추천** — 모든 전략이 채점용으로 한 게임씩 내고, 공개 5게임은 가중치로 전략을 뽑아 구성합니다. 회차 번호를 시드로 써서 다시 돌려도 결과가 같습니다.
5. **배포** — 데이터가 커밋되고 Pages가 갱신됩니다.

모든 단계가 멱등적이라 같은 주에 몇 번을 다시 돌려도 중복 채점이나 중복 추천이 생기지 않습니다.

## 🧠 전략

| 전략 | 방식 |
|---|---|
| 빈도형 | 최근 100회 출현 빈도로 가중 추출 |
| 미출현형 | 오래 안 나온 번호일수록 가중 |
| 균형형 | 홀짝 2~4개, 합계 100~175, 3개 구간 이상에 걸치도록 필터 |
| 비인기형 | 생일 번호(1~31) 3개 이하, 연속·배수 패턴 제외 |
| 무작위 | 대조군 |

> [!TIP]
> 실제 효과가 있는 건 **비인기형**뿐입니다. 당첨 확률은 같지만, 사람들이 많이 고르는 조합을 피하면 당첨됐을 때 나눠 갖는 사람이 줄어듭니다.

## 🚀 직접 돌려 보기

**포크해서 쓰기**

1. 이 저장소를 Fork
2. **Settings → Pages → Source**를 `GitHub Actions`로 설정
3. **Actions → weekly → Run workflow**로 첫 실행

**로컬에서**

```bash
git clone https://github.com/spro1/lotto-lab.git && cd lotto-lab
python3 pipeline/test_pipeline.py      # 자체 점검
python3 pipeline/fetch.py && python3 pipeline/evaluate.py && python3 pipeline/recommend.py

# 페이지 미리보기 (워크플로와 같은 방식으로 docs + data를 합침)
rm -rf _site && mkdir _site && cp -r docs/* data _site/ && python3 -m http.server -d _site 8000
```

> [!NOTE]
> 수집에 실패하면 이슈가 자동 생성됩니다. **Run workflow**의 `manual` 칸에 `회차,번호1,…,번호6,보너스`를 넣으면 수동으로 채울 수 있습니다.

## 📁 구조

```
lotto-lab/
├─ .github/workflows/weekly.yml   주간 실행 · Pages 배포 · 실패 알림
├─ pipeline/
│  ├─ fetch.py                    동행복권 당첨번호 수집
│  ├─ evaluate.py                 채점 + 가중치 갱신
│  ├─ strategies/                 추천 전략 5종
│  ├─ recommend.py                다음 회차 추천
│  └─ test_pipeline.py            자체 점검
├─ data/
│  ├─ draws.json                  전 회차 당첨번호
│  ├─ picks.json                  회차별 추천 기록
│  └─ scores.json                 전략별 누적 성적 · 가중치
└─ docs/index.html                Pages 화면
```

<details>
<summary><b>데이터 형식</b></summary>

```jsonc
// draws.json
[{ "round": 1252, "date": "2026-11-28", "numbers": [9, 19, 23, 28, 33, 44], "bonus": 43 }]

// picks.json — strategies: 채점용(전략당 1게임), games: 공개 5게임
{ "1253": {
    "strategies": { "빈도형": [1, 19, 30, 33, 38, 40] },
    "games": [{ "strategy": "비인기형", "numbers": [1, 25, 31, 33, 36, 45] }] } }

// scores.json
{ "빈도형": { "ema": 0.8, "weight": 0.2, "history": [{ "round": 1253, "hits": 1, "weight": 0.2 }] } }
```

</details>

## ⚠️ 면책

당첨번호는 [동행복권](https://www.dhlottery.co.kr) 결과를 주 1회 조회해 사용합니다. 당첨 확인과 지급은 반드시 공식 결과로 하세요. 이 프로젝트는 동행복권과 관계가 없습니다.
