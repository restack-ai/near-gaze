# 05. MPFB2 머리 여러 개 렌더 시험

CC0 MPFB2 머리 16개를 파일럿과 같은 카메라로 렌더해도 검증 오차는 13.89°에서 14.33°로 나아지지 않는다. 머리 여러 개는 오프셋을 없애지만, 출력 폭은 yaw 0.36~0.42에 그대로 머문다.

## 질문

머리 하나짜리 파일럿([03](03-matched-render-pilot.md))의 병목은 좁은 출력 폭이다. MPFB2의 CC0 자산으로 머리 여러 개를 만들어 같은 카메라로 렌더하면 그 병목이 없어지는가? 운영자가 2026-12-03에 이 시험을 다음 작업으로 골랐다([report.md 결정 기록](../../report.md#결정-기록)).

## 설정

- 렌더. MPFB 2.0.18(코드 GPL-3.0, 출력에는 들어가지 않는다)과 CC0 MakeHuman 자산이다. 카메라, LED, 카메라 look, 라벨, kappa는 파일럿의 것을 그대로 쓴다. 머리마다 성별, 나이, 체형, 세 갈래 민족 혼합, 눈 주변 형상, 피부, 눈썹, 속눈썹, 홍채가 무작위로 정해진다. 눈꺼풀은 눈의 pitch를 따라 돌게 만들었다.
- 조건. 기본은 머리 20개 × 200장이고, 16개로 학습하고 4개로 에폭을 고른다. 프레임 수 점은 같은 머리 × 1,000장이고, 머리 수 점은 머리 80개 × 50장(64개 학습)이다. 진단 점 둘을 더했다. look 맞춤은 감마를 낮춰 밝은 화소가 덜 잘리게 한 것이고, 고정 눈꺼풀은 눈꺼풀이 시선을 따라가지 않게 한 것이다.
- 학습. 파일럿과 같은 `GazeNet`, 스텝당 128장, 10,000 스텝이다.
- 평가. VRGaze 검증 6명, 두 눈, `label_ok`, seed 3개. 테스트 피험자는 쓰지 않았다. 실제 라벨은 학습에도 에폭 선택에도 쓰지 않았다.
- 실행 전에 정한 것. 2026-12-03 13:58 KST에 게이트 규칙, 실행 계획, 판정 규칙을 적었다. 프레임 중앙값이 10° 이하이고 출력 폭이 yaw 0.6, pitch 0.5 이상이면 "병목을 없앤다"다. 파일럿보다 1° 이상 낮거나 두 출력 폭이 파일럿의 1.5배에 이르면 "돕지만 없애지는 못한다"다. 나머지는 "도움이 안 된다"다. 프레임 수 점과 머리 수 점에는 0.5° 규칙을 따로 두었다. look 맞춤 점의 규칙은 14:27, 고정 눈꺼풀 점의 규칙은 15:15에 각각 그 실행 전에 적었다.
- 의존 자산. VRGaze(라이선스 없음). 렌더 자산은 CC0다. RIT-Eyes와 Nymeria에는 의존하지 않는다.

![MPFB2 게이트 시트](../images/mpfb-heads-gate.jpg)

그림. 이 실험이 전체 렌더 전에 통과해야 했던 게이트의 시트다. 1, 3, 5, 7번째 줄은 MPFB 머리 0~3의 첫 12장 렌더(카메라 look 적용 뒤)이고, 바로 아래 2, 4, 6, 8번째 줄은 같은 라벨에 가장 가까운 VRGaze 학습 피험자의 실제 프레임이다. 출처는 [`reports/phase2/mpfb-heads-gate.jpg`](../../reports/phase2/mpfb-heads-gate.jpg)이고 그대로 복사했다. 실제 프레임은 VRGaze라서 라이선스가 없다. 렌더는 CC0 자산으로 만들었다. 조정자는 이 시트에서 렌더가 대비가 강하고 눈이 프레임 안에서 작게 잡힌다고 봤다.

## 결과

검증 피험자 6명, 두 눈, `label_ok`, seed 3개. 위 네 행은 [report.md](../../report.md#mpfb2-머리-여러-개-렌더-시험), 아래 두 행은 [mpfb-heads](../../reports/phase2/mpfb-heads.md)에서 가져왔다. 출력 폭은 실제 시선이 1° 움직일 때 예측이 움직이는 각도다. 학습 머리 수는 에폭 선택용 머리를 뺀 값이다.

| 학습 렌더 | 프레임 중앙값 (°) | yaw 출력 폭 | pitch 출력 폭 | pitch 상관 | pitch 오프셋 (°) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 파일럿: Swirski 머리 1개, 3,200장 | 13.89 ± 0.25 | 0.36 | 0.23 | 0.71 | -6.49 |
| MPFB 머리 16개, 3,200장 | 14.33 ± 0.61 | 0.37 | 0.08 | 0.40 | -0.54 |
| MPFB 머리 16개, 16,000장 | 13.53 ± 0.15 | 0.37 | 0.17 | 0.67 | +1.98 |
| MPFB 머리 64개, 3,200장 | 13.98 ± 0.56 | 0.39 | 0.06 | 0.29 | +1.71 |
| look 맞춤: 기본 렌더, 낮은 감마 | 13.59 ± 0.69 | 0.42 | 0.10 | 0.48 | -1.12 |
| 고정 눈꺼풀: 기본 머리와 시선 | 16.31 ± 0.24 | 0.30 | -0.08 | -0.24 | -1.03 |
| 영상 없이 정면만 찍기 | 18.56 | | | | |

## 의미

출처는 [report.md](../../report.md#mpfb2-머리-여러-개-렌더-시험)와 [mpfb-heads](../../reports/phase2/mpfb-heads.md)다.

- 머리 수를 늘려도 나아지지 않는다. 실행 전에 적은 규칙으로는 "도움이 안 된다"다.
- 머리 여러 개는 오프셋을 없앤다. pitch 오프셋이 -6.49°에서 -0.54°로 줄고, 피험자별 오프셋 RMS가 5.3°에서 2.7°로 준다. 남는 오차는 좁은 출력 폭에서 온다.
- yaw 출력 폭은 모든 조건에서 0.36~0.42다. 렌더러 두 종, 머리 1~80개, 3,200~16,000장, 밝기 맞춤, 눈꺼풀 방식을 바꿔도 같다. 출력을 누르는 원인은 지금까지 만든 모든 렌더가 공유한다.
- 머리가 16개를 넘으면 머리보다 프레임 수가 효과가 있다. 16,000장은 3,200장보다 0.80° 낮고, 머리 64개는 0.35° 낮다. 둘 다 seed 표준편차의 한두 배 크기다.
- look 맞춤은 0.74° 낮아 1° 규칙에 못 미친다. 잘린 화소는 원인이 아니다.
- 고정 눈꺼풀은 2° 나쁘고 pitch 상관이 음수가 된다. 시선을 따라가는 눈꺼풀이 오히려 pitch 읽기를 돕고 있었다.
- 렌더된 눈은 라벨 1°당 동공이 실제 눈보다 yaw 1.4배, pitch 1.7배 멀리 움직인다. 이 차이가 원인인지는 [06 렌더된 눈의 기하](06-eye-geometry.md)에서 시험했고 원인이 아니었다.
- 게이트. 작업자가 정한 시트 기준은 결함 프레임이 200장 중 2% 이하인 것이다. 결함은 눈꺼풀이 안구를 뚫는 것, 얼굴에 구멍이 나는 것, 실제 눈이라면 동공이 보일 라벨에서 동공이 가려지는 것이다. 이 기준을 한 프레임 차이로 넘지 못했다(5장, 2.5%). 중단 조건(한 번 고친 뒤 5% 초과)에는 걸리지 않아 계속 진행했고, 작업자는 조정자가 이를 약한 실패로 볼 수 있다고 적었다.
- 미해결. MPFB의 형상 파일(`.target.gz`)에는 파일별 CC0 표기가 없다. 저장소의 `LICENSE.md`가 이 파일들을 CC0로 명시한다.

## 확인한 것

- 조정자는 표의 프레임 중앙값을 실행 파일 15개에서 다시 계산했고 모두 일치했다. 평가 피험자가 검증 6명임을 확인했고, 게이트 시트를 직접 봤다. 출력 폭과 상관은 작업자의 측정이고 다시 재지 않았다([report.md](../../report.md#mpfb2-머리-여러-개-렌더-시험)).
- 작업자는 모든 캐시의 모든 프레임에서 Blender의 눈 자세가 라벨과 0.01° 안에서 일치함을 확인했다. 기본 렌더 4,000장 중 3,862장에서 동공 덩어리를 찾았고, 그 중심은 라벨을 투영한 점에서 중앙값 7.5 px 떨어진다. yaw 부호를 뒤집으면 56.0 px, pitch 부호를 뒤집으면 57.9 px다.
- `tests/test_mpfb.py`가 학습 설정이 MPFB 캐시만 읽고, VRGaze는 평가 캐시로만 열고, 검증 피험자만 채점하는지 확인한다.
- 실행 기록. 스텝당 128장, 누적 없음, 모든 실행의 peak VRAM 2.04 GiB, seed당 323~434초다. 모든 실행이 프로젝트 GPU lock을 잡아 다른 프로젝트 작업과 GPU를 나누지 않았다. 렌더에 GPU 약 0.6시간, 학습과 분해에 약 1.6시간을 썼다.

## 재실행

```
bash scripts/setup_render.sh
bash scripts/setup_mpfb.sh
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_vrgaze.toml --out data/mpfb/main
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/main --per-head 200
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/main --out data/cache/mpfb/h20f200 --per-head 200
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_heads20.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_heads20
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_heads20
```

프레임 수, 머리 수, look 맞춤, 고정 눈꺼풀 점의 렌더와 캐시 명령은 [mpfb-heads](../../reports/phase2/mpfb-heads.md)의 How to run it에 있다.

## 보고서와 실행 폴더

- 보고서: [mpfb-heads](../../reports/phase2/mpfb-heads.md), 자산 조사는 [머리와 눈 자산 조사](../topics/asset-survey.md)
- 설정: [`configs/mpfb_vrgaze.toml`](../../configs/mpfb_vrgaze.toml)(렌더), [`configs/mpfb_heads20.toml`](../../configs/mpfb_heads20.toml), [`configs/mpfb_heads20_frames1000.toml`](../../configs/mpfb_heads20_frames1000.toml), [`configs/mpfb_heads80.toml`](../../configs/mpfb_heads80.toml), [`configs/mpfb_heads20_look.toml`](../../configs/mpfb_heads20_look.toml), [`configs/mpfb_heads20_lids.toml`](../../configs/mpfb_heads20_lids.toml)
- 실행 폴더: `runs/mpfb_heads20/`, `runs/mpfb_heads20_frames1000/`, `runs/mpfb_heads80/`, `runs/mpfb_heads20_look/`, `runs/mpfb_heads20_lids/` (로컬 링크 `runs` 아래, git에는 없다)
