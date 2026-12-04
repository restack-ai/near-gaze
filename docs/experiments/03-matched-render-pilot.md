# 03. 카메라를 맞춘 렌더 파일럿 (Swirski 머리 1개)

VRGaze 카메라를 영상에서 추정하고 그 카메라로 머리 1개를 렌더하면 검증 피험자에서 17.12°가 13.89°로 내려간다. 모델이 pitch를 읽기 시작하지만 출력 폭은 실제의 3분의 1에 그친다.

## 질문

VRGaze 카메라에 맞춘 렌더가 실제 VRGaze 영상으로 옮겨가는가? [02](02-synthetic-baseline.md)의 S-General에는 VRGaze 시점의 프레임이 하나도 없었다.

## 설정

- 렌더러. Swirski eyemodel(MIT 코드, CC0 머리)과 Blender 4.5.17이다. 머리는 1개다. 4,000장을 렌더해 3,200장으로 학습하고 800장으로 에폭을 고른다.
- 카메라. VRGaze는 카메라 수치를 공개하지 않는다. 작업자가 공개된 동공 중심과 반사점 10개의 위치로 카메라, LED 고리, 세션별 눈 위치를 맞췄다. 이 피팅에는 gaze 라벨을 쓰지 않았다. 잔차는 400 px 기준 동공 0.50 px, 반사점 1.84 px(중앙값)다.
- 라벨. 렌더 라벨은 visual axis다. 광축을 인구 평균 kappa(코 쪽 5°, 위 1.5°)만큼 돌린 값이고, 광축은 `extra_optical_axis`에 따로 둔다.
- 학습. `GazeNet`, 스텝당 128장, 10,000 스텝, AdamW 1e-3, weight decay 0.05, one-cycle, weak 증강이다.
- 평가. VRGaze 검증 6명, 두 눈, `label_ok`, seed 3개. 테스트 피험자는 채점하지 않았다.
- 실행 전에 정한 것. 2026-12-02 21:02 KST에 판정 규칙과 기대치를 적었다. 프레임 중앙값이 10° 이하이고 yaw와 pitch 상관이 모두 0.8 이상이면 "옮겨간다", 15° 이상이거나 pitch 상관이 0.5 미만이면 "옮겨가지 않는다", 그 사이는 "부분적"이다. 21:07에 프레임 수 규칙을 더했다. 800장 모델이 3,200장 모델과 1° 안이면 프레임 수는 한계가 아니다.
- 실제 라벨을 쓴 곳. 학습 피험자의 라벨을 세 번 썼다. 피팅한 카메라의 사후 점검, 채택하지 않은 라벨 피팅 카메라, 진단 실행 하나(`swirski_pilot_scaled`)다. 검증과 테스트 피험자의 라벨은 학습에 닿지 않았다.
- 의존 자산. VRGaze(라이선스 없음). Swirski 렌더러는 MIT와 CC0라서 상업적으로 깨끗하다.

![파일럿 렌더와 VRGaze 실제 프레임](../images/swirski-pilot-vs-vrgaze.jpg)

그림. 이 실험의 작업자가 보고서용으로 만든 비교 그림이다. 위 줄은 파일럿 렌더 10장이다(Swirski eyemodel, 머리 1개, 맞춘 카메라, 카메라 look 적용 뒤). 아래 줄은 각 렌더의 라벨과 가장 가까운 라벨을 가진 VRGaze 학습 피험자의 slot 0 실제 프레임이다. 출처는 `data/_scratch/matched-render-pilot/out/pairs_pilot.png`(`scripts/pair_grid.py`)이고 JPEG로 다시 저장했다. 아래 줄의 VRGaze 프레임에는 라이선스가 없다.

## 결과

검증 피험자 6명, 두 눈, `label_ok`(48,302쌍). 출처는 [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)이고, 프레임 중앙값은 [report.md Phase 2 표](../../report.md#phase-2-결과-합성-데이터)와 같다. 출력 폭은 실제 시선이 1° 움직일 때 예측이 움직이는 각도이고, 상관은 피험자 안의 상관이다.

| 학습 렌더 | 프레임 중앙값 (°) | E50U50 (°) | yaw 출력 폭 | pitch 출력 폭 | yaw 상관 | pitch 상관 | seed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S-General 40,000장 ([02](02-synthetic-baseline.md)) | 17.12 ± 0.55 | 16.52 ± 0.15 | 0.20 | 0.01 | 0.70 | 0.11 | 3 |
| Swirski 머리 1개 3,200장 | 13.89 ± 0.25 | 12.82 ± 0.14 | 0.36 | 0.23 | 0.88 | 0.71 | 3 |
| 영상 없이 정면만 찍기 | 18.56 | 19.16 | | | | | 해당 없음 |

같은 렌더에서 프레임 수와 라벨 배율만 바꾼 실행이다. 모두 10,000 스텝이다.

| 실행 | 학습 렌더 | 프레임 중앙값 (°) | seed |
| --- | ---: | ---: | ---: |
| `swirski_pilot_1k` | 800 | 13.70 | 1 |
| `swirski_pilot_2k` | 1,600 | 13.39 | 1 |
| `swirski_pilot` | 3,200 | 13.89 ± 0.25 | 3 |
| `swirski_pilot_scaled`: 라벨을 yaw 1.49배, pitch 1.71배 | 3,200 | 14.54 | 1 |

## 의미

출처는 [report.md Phase 2 결과](../../report.md#phase-2-결과-합성-데이터)와 [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)이다.

- 판정은 "부분적 전이"다. 13.89°는 10°와 15° 사이다.
- 카메라를 맞추면 pitch 신호가 생긴다. pitch 상관이 0.11에서 0.71로 오른다. S-General의 왼쪽 눈에서 보이던 yaw와 pitch의 섞임(-0.20)도 사라진다(-0.01).
- 출력 폭이 좁다. 예측은 실제 범위의 yaw 36%, pitch 23%만 움직인다.
- 프레임 수는 한계가 아니다. 800장, 1,600장, 3,200장이 모두 1° 안이다.
- 렌더된 동공은 라벨 1°당 실제 동공보다 yaw 1.49배, pitch 1.71배 멀리 움직인다. 라벨을 그만큼 키워 학습하면 출력 폭은 예측대로 커지지만(yaw 0.36에서 0.51, pitch 0.23에서 0.43) 피험자 오프셋도 같이 커져서 오차는 14.54°다(seed 1개).
- 공유 선형 사상과 피험자 오프셋을 채점 프레임에 맞춰 빼면 7.29 ± 0.29°다. 진단 값이고 보정 결과가 아니다.
- 전체 pitch 오프셋은 -6.49 ± 0.62°다. 카메라 점검이 예상한 -1.6°보다 크고, 원인은 찾지 못했다.
- 작업자의 권고. 머리 하나 렌더를 키우지 말고, 맞춘 카메라는 유지하고, 머리와 눈을 바꿔 가며 렌더한다. 이 권고가 [05 MPFB2 머리 여러 개](05-mpfb-heads.md)로 이어졌다.

## 확인한 것

- 작업자는 렌더 4,000장 모두에서 Blender의 눈 자세가 계획한 광축과 0.01° 안에서 같은지 확인했다. 라벨을 투영한 점이 렌더된 동공에서 중앙값 3.8 px 떨어진다. yaw 부호를 뒤집으면 49 px, pitch 부호를 뒤집으면 54 px다. 이 행들은 `tests/test_swirski.py`에 있다.
- 작업자는 렌더와 실제 프레임을 나란히 놓고 렌더 설정(반사점 위치, 눈꺼풀, 동공 크기, 노출, 모서리 어둡기)을 고쳤다. 마지막 캐시의 프레임 중앙 밝기는 실제와 같다(p10, p50, p90이 156, 178, 200 대 153, 178, 200).
- report.md에는 이 실험의 수치를 조정자가 다시 계산한 기록이 없다.
- 실행 기록. seed당 808~1,034초, peak VRAM 1.48~2.04 GiB다. 지도학습 seed 2와 다른 작업자의 학습이 GPU를 같이 썼다. 렌더 4,000장은 Blender 프로세스 하나로 84분 걸렸고 이때도 GPU를 나눠 썼다.

## 재실행

```
bash scripts/setup_render.sh
uv run --no-sync python -m near_gaze.datasets.swirski plan --config configs/swirski_vrgaze.toml --out data/swirski/pilot
uv run --no-sync python -m near_gaze.datasets.swirski render --src data/swirski/pilot --jobs 1
uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/swirski_pilot.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/swirski_pilot
uv run --no-sync python -m near_gaze.evaluate breakdown runs/swirski_pilot
```

프레임 수와 라벨 배율 실행의 캐시와 설정은 [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)의 How to run it에 있다.

## 보고서와 실행 폴더

- 보고서: [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)
- 설정: [`configs/swirski_vrgaze.toml`](../../configs/swirski_vrgaze.toml)(카메라와 렌더), [`configs/swirski_pilot.toml`](../../configs/swirski_pilot.toml)(학습)
- 실행 폴더: `runs/swirski_pilot/`, `runs/swirski_pilot_1k/`, `runs/swirski_pilot_2k/`, `runs/swirski_pilot_scaled/` (로컬 링크 `runs` 아래, git에는 없다)
