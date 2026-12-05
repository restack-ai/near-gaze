# 06. 렌더된 눈의 기하 시험

MPFB 눈을 해부학 값에 맞춰 다시 렌더해도 검증 오차는 13.53°에서 13.71°로 seed 편차 안에 있다. 눈의 기하는 좁은 출력 폭의 원인이 아니다.

## 질문

지금까지의 모든 합성 렌더로 학습한 모델은 yaw 출력이 실제 범위의 약 0.4배만 움직인다. 렌더된 동공이 라벨 1°당 실제 동공보다 yaw 1.4배, pitch 1.7배 멀리 움직이는 것이 그 원인인가? 조정자의 가설은 실제 눈은 해부학에 맞고 렌더된 눈은 맞지 않는다는 것이었다.

## 설정

- 측정. 작업자가 두 렌더러의 눈을 Blender 장면에서 mm 단위로 읽어 해부학 문헌과 비교했다. 회전 중심은 Ohlendorf 외 2022, 홍채는 Aguirre 2019다. 실제 눈은 VRGaze 학습 피험자의 slot 0 프레임에서 쟀다. 이 측정에는 학습 피험자의 라벨을 썼고, 검증과 테스트 피험자의 라벨은 읽지 않았다.
- 교정. MPFB 눈에 위아래 회전 중심을 좌우 회전 중심보다 2.8 mm 앞에 두었고, 머리마다 홍채 폭을 10.2~12.1 mm에서 뽑았다. 머리, 시선, 프레임, 카메라, 조명, 눈꺼풀은 [05](05-mpfb-heads.md)의 프레임 수 점(머리 16개 × 1,000장)과 같다.
- 학습과 평가. 05의 프레임 수 점과 같은 학습이다. VRGaze 검증 6명, 두 눈, `label_ok`, seed 3개로 평가했다.
- 실행 전에 정한 것. 전제의 측정은 2026-12-03 17:23 KST, 렌더 전에 적었다. 게이트 규칙과 실행 계획은 17:24, 판정 규칙은 17:24에 학습 전에 적었다. 프레임 중앙값이 13.03° 이하이고 출력 폭 하나가 1.2배 이상 오르면 "원인이다"다. pitch 출력 폭만 0.20 이상이 되고 중앙값이 13.03°보다 높으면 "pitch 읽기에는 관여하지만 정확도를 제한하지 않는다"다. 나머지는 "원인이 아니다"다.
- 의존 자산. VRGaze(라이선스 없음). MPFB 자산은 CC0, Swirski 렌더러는 MIT와 CC0다.

![limbus 측정](../images/eye-geometry-limbus.jpg)

그림. 이 실험의 limbus 측정이다. 윗줄은 VRGaze 학습 피험자의 실제 프레임 6장과 검출기가 찾은 limbus 원(빨강)이다. 아랫줄은 MPFB 렌더 6장과 투영한 limbus(노랑), 검출기의 원(빨강)이다. 출처는 [`reports/phase2/eye-geometry-limbus.jpg`](../../reports/phase2/eye-geometry-limbus.jpg)이고 그대로 복사했다. 윗줄의 VRGaze 프레임에는 라이선스가 없다. 조정자는 이 그림에서 실제 프레임에는 반사점이 고리 모양으로 8~10개 보이고 홍채와 흰자의 대비가 약하며, 렌더에는 반사점 고리가 없고 홍채 무늬, 속눈썹, 흰자의 대비가 강하다고 봤다.

## 결과

검증 피험자 6명, 두 눈, `label_ok`, seed 3개. 출처는 [report.md 렌더된 눈의 기하](../../report.md#렌더된-눈의-기하)다.

| 학습 렌더 | 프레임 중앙값 (°) | yaw 출력 폭 | pitch 출력 폭 | yaw 상관 | pitch 상관 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 교정 전: MPFB 머리 16개, 16,000장 | 13.53 ± 0.15 | 0.37 | 0.17 | 0.85 | 0.67 |
| 해부학 값에 맞춘 눈, 같은 머리와 프레임 | 13.71 ± 0.46 | 0.35 | 0.15 | 0.83 | 0.61 |

라벨 1°당 동공 이동을 홍채 폭으로 나눠 해부학적 눈과 비교한 값이다. 출처는 [eye-geometry](../../reports/phase2/eye-geometry.md)이고, 작업자의 측정이다.

| 눈 | yaw, 해부학 대비 | pitch, 해부학 대비 |
| --- | ---: | ---: |
| Swirski 눈 (파일럿) | 1.35 | 1.75 |
| MPFB 눈 (교정 전) | 1.04 | 1.34 |
| VRGaze 실제 눈 | 0.74~0.85 | 0.74~0.85 |

## 의미

출처는 [report.md](../../report.md#렌더된-눈의-기하)와 [eye-geometry](../../reports/phase2/eye-geometry.md)다.

- 눈의 기하는 원인이 아니다. 실행 전에 적은 규칙으로 "원인이 아니다"다.
- 조정자의 가설은 일부만 맞았다. Swirski 눈은 해부학 값에서 벗어난다. MPFB 눈은 yaw가 해부학 값의 1.04배로 맞고, 회전 중심을 하나만 쓰기 때문에 pitch만 1.34배로 벗어난다.
- 해부학 값에서 벗어나는 쪽은 오히려 실제 프레임이다. VRGaze의 동공은 라벨 1°당 해부학적 눈의 0.74~0.85배만 움직인다. 원인 후보는 두 가지다. VRGaze 라벨이 눈의 회전을 크게 적고 있거나, 피험자들의 회전 중심이 문헌 표본보다 동공에 가깝다. 이 실험에서는 어느 쪽인지 가리지 못했다. 후속 시험 [10](10-label-scale.md)이 회전 중심에 기대지 않는 측정으로 VRGaze 라벨이 회전을 크게 적는다는 것을 보였다. 라벨 1°가 회전 약 0.85°(yaw)와 0.83°(pitch)이고, 이 값은 추론한 추정이다.
- 교정은 렌더에는 먹혔고 모델에는 먹히지 않았다. 렌더된 동공의 pitch 이동량은 교정 전의 0.76배로 줄었지만 모델의 pitch 출력 폭은 그대로다.
- 기하로 설명되는 압축은 0.74~0.85배까지다. 측정된 출력 폭 0.35~0.37이 되려면 약 0.45배의 요인이 더 필요하고, 기하를 바꾼 어떤 시도도 이 요인을 건드리지 못했다. 남은 후보는 렌더와 실제 영상의 생김새 차이다(추론). 후속 시험 [11](11-appearance-gap.md)이 가장 큰 생김새 차이 네 가지를 하나씩 맞췄고, 어느 것도 원인이 아니었다.
- 교정 뒤 전체 pitch 오프셋은 +1.98°에서 +4.14°로 커졌다. 좌우 눈 slot 사이의 yaw-pitch 섞임(-0.22와 +0.23)은 그대로다.

## 확인한 것

- 조정자는 두 행의 프레임 중앙값을 실행 파일에서 다시 계산했고 일치했다. limbus 측정 그림을 직접 봤다. 해부학 수치와 요인 분해는 작업자의 측정이고 다시 재지 않았다([report.md](../../report.md#렌더된-눈의-기하)).
- 작업자는 게이트 렌더 200장에서 라벨 점검, 동공 이동의 pitch 대 yaw 비율(0.79, 해부학 0.83), 홍채 폭(목표의 1.5% 안), 눈꺼풀 결함을 확인했고 한 번에 통과했다. 기존 렌더 설정 네 개가 계획을 바이트 단위로 그대로 낸다는 테스트를 붙였다.
- 실행 기록. 스텝당 128장, 누적 없음, peak VRAM 2.04 GiB, seed당 430~433초다. 프로젝트 GPU lock을 잡고 돌렸다. 게이트와 렌더 0.34시간, 학습 0.36시간으로 GPU 약 0.7시간을 썼다.

## 재실행

```
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_geo_vrgaze.toml --out data/mpfb/geo
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/geo --per-head 1000 --jobs 2
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/geo --out data/cache/mpfb/geo_h20f1000 --per-head 1000
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_geo_heads20_frames1000.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_geo_heads20_frames1000
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_geo_heads20_frames1000
```

GPU가 필요 없는 기하 측정 스크립트는 [eye-geometry](../../reports/phase2/eye-geometry.md)의 How to run it에 있다.

## 보고서와 실행 폴더

- 보고서: [eye-geometry](../../reports/phase2/eye-geometry.md)
- 설정: [`configs/mpfb_geo_vrgaze.toml`](../../configs/mpfb_geo_vrgaze.toml)(렌더), [`configs/mpfb_geo_heads20_frames1000.toml`](../../configs/mpfb_geo_heads20_frames1000.toml)(학습)
- 실행 폴더: `runs/mpfb_geo_heads20_frames1000/` (로컬 링크 `runs` 아래, git에는 없다)
