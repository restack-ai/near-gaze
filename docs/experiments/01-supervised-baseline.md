# 01. 지도학습 기준선 (VRGaze)

실제 VRGaze 라벨로 학습한 ResNet-18이 처음 보는 피험자 7명에서 보정 없이 프레임 중앙값 2.84 ± 0.13°를 낸다. 이후 모든 실험은 이 값과 비교한다.

## 질문

실제 라벨이 있을 때 오차는 어디까지 내려가는가? 이 값이 "실제 라벨이 있을 때의 상한" 근사치이고, 합성 데이터나 다른 기기에서 출발한 모델이 따라잡아야 할 목표다.

## 설정

- 데이터. `data/cache/vrgaze/r200s2`. 양안 쌍 626,357개, 200×200, 68명이다. 라벨은 VR 화면의 타깃에서 나온다. 학습은 `label_ok` 프레임으로 하고, 평가는 `label_ok`(58,295쌍)와 고정 응시 구간 `static&label_ok`(987쌍)에서 한다. 캐시와 마스크는 [gaze 좌표계와 캐시 형식](../topics/gaze-and-cache.md)에 있다.
- 모델. ResNet-18 하나를 두 눈이 공유하고, 눈마다 예측한 뒤 평균한다. 파라미터는 11,171,779개다. ImageNet 가중치 없이 무작위로 초기화했다.
- 학습. 20 에폭, 배치 128쌍, AdamW(learning rate 1e-3, weight decay 0.05), `OneCycleLR`, 눈마다 단위 벡터에 L1 손실, gamma와 크기를 흔드는 weak 증강이다. 에폭은 검증 피험자의 프레임 중앙값으로 골랐다.
- 분할. 학습 55명, 검증 6명(`val_subjects = 6`, `split_seed = 0`), 테스트는 공식 7명이다. 같은 세션의 프레임은 한쪽에만 둔다. 규칙은 [평가 규칙](../topics/evaluation-rules.md)에 있다.
- 실행 전에 정한 것. 학습 예산, 마스크, 검증 피험자는 세 seed를 돌리기 전에 [train-eval 보고서](../../reports/phase1/train-eval.md)의 Decisions 절에 적었다.
- 보정. 사용자별 보정은 하지 않았다.
- 의존 자산. VRGaze(라이선스 없음). 이 결과는 연구용으로만 읽는다.

![VRGaze 캐시의 실제 프레임](../images/vrgaze-frames.jpg)

그림. VRGaze 캐시 `data/cache/vrgaze/r200s2`의 실제 프레임이다. 한 줄이 학습 피험자 한 명이다(id001, id004, id205, id210). 각 줄에는 그 피험자의 `label_ok` 프레임 중 yaw가 가장 큰 쌍, 가장 작은 쌍, pitch가 가장 큰 쌍, 가장 작은 쌍, 정면에 가장 가까운 쌍이 왼쪽부터 놓여 있다. 쌍마다 slot 0(왼쪽 눈)과 slot 1(오른쪽 눈, 좌우 반전해 저장)이 나란히 있다. 렌더는 없다. 출처는 Phase 5 작업자가 `montage.py`로 만든 `data/_scratch/device-transfer/vrgaze_montage.png`이고, 크기를 그대로 두고 JPEG로 다시 저장했다. VRGaze 프레임에는 라이선스가 없다.

## 결과

테스트 피험자 7명, 두 눈 평균, 보정 없음, seed 3개의 평균 ± 표준편차다. 출처는 [report.md의 지도학습 기준선](../../report.md#지도학습-기준선-vrgaze)이다.

| 지표 (°) | `label_ok` (58,295쌍) | 고정 응시 구간 (987쌍) |
| --- | --- | --- |
| 프레임 50 / 75 / 95 백분위 | 2.84 ± 0.13 / 3.84 ± 0.18 / 5.90 ± 0.39 | 2.67 ± 0.08 / 3.82 ± 0.14 / 5.76 ± 0.64 |
| E50U50 / E75U75 / E90U90 | 2.56 ± 0.23 / 4.16 ± 0.27 / 6.13 ± 0.69 | 2.34 ± 0.24 / 3.71 ± 0.29 / 5.47 ± 0.59 |

영상을 보지 않고 정면만 찍으면 같은 프레임에서 18.63°다([synthetic-baseline](../../reports/phase2/synthetic-baseline.md)).

## 의미

출처는 [report.md](../../report.md#지도학습-기준선-vrgaze)다.

- 남는 오차의 큰 부분은 사람별 고정 오프셋이다. 피험자별 오프셋을 빼면 프레임 중앙값이 2.84°에서 1.59 ± 0.01°로 내려간다. 이 값은 진단용이다. 오프셋을 채점하는 프레임에서 맞췄기 때문에 보정 결과가 아니다.
- 모델 출력은 실제 시선의 94~96%를 따라가고, 상관은 0.99다.
- 학습을 길게 해도 나아지지 않는다. 검증 오차는 3 에폭 이후 멈췄고 학습 손실만 계속 줄었다.
- 두 눈 평균의 효과가 크다. 한쪽 눈만 쓰면 4.39°와 5.13°다.
- 테스트 피험자가 7명뿐이라 U75와 U90은 한두 사람의 값에 좌우된다.
- 논문의 VRGaze 수치는 이 표와 비교하지 않는다. GazeShift 논문의 수치(예: 1.84° 평균 오차)는 모두 사람별 보정 뒤의 값이다([Phase 0 vrgaze](../../reports/phase0/vrgaze.md)).

## 확인한 것

- 조정자는 VRGaze 캐시를 직접 열어 개수, 피험자 분할, 라벨 값, 좌우 부호를 확인했다. 두 피험자에 걸친 세션은 없다([report.md 데이터 캐시](../../report.md#데이터-캐시)).
- 작업자(train-eval)는 지표를 손으로 계산한 값과 대조하는 테스트, 분할 테스트, 좌우 반전 오류와 누수를 잡는 toy 학습 테스트를 붙였다. `evaluate run`이 학습 중의 테스트 지표를 0.002° 안에서 재현했다([train-eval](../../reports/phase1/train-eval.md)).
- 세 seed는 하네스의 세 판에서 돌았다. head-count 작업자가 세 판이 toy 설정에서 비트 단위로 같은 로그, 지표, 가중치를 낸다는 것을 확인했다([head-count](../../reports/phase2/head-count.md)의 Open questions).
- 실행 기록. peak VRAM 2.79 GiB. GPU를 혼자 쓴 seed 0이 72분, GPU를 나눠 쓴 seed 1과 2가 118분과 171분이다([report.md](../../report.md#지도학습-기준선-vrgaze)).

## 재실행

```
uv run --no-sync python -m near_gaze.datasets.vrgaze prepare --src data/vrgaze --out data/cache/vrgaze/r200s2
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised
```

데이터는 `scripts/download_data.sh vrgaze`로 받는다. GPU를 쓰는 명령은 `scripts/gpu.sh`를 앞에 붙여 실행한다([shared-rules](../../reports/shared-rules.md)).

## 보고서와 실행 폴더

- 보고서: [train-eval](../../reports/phase1/train-eval.md), [vrgaze 어댑터](../../reports/phase1/vrgaze.md), [report.md Phase 1 결과](../../report.md#phase-1-결과-평가-체계와-기준선)
- 설정: [`configs/vrgaze_supervised.toml`](../../configs/vrgaze_supervised.toml)
- 실행 폴더: `runs/vrgaze_supervised/seed0`, `seed1`, `seed2`. `runs`는 `/data/near-gaze/runs`를 가리키는 로컬 링크라서 git에는 없다.
