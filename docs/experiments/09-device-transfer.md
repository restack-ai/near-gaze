# 09. 기기 간 전이 (Aria Gen 1에서 VRGaze로)

Aria Gen 1(Nymeria)로 학습한 모델을 VRGaze에 그대로 옮기면 12.73 ± 0.57°라서 쓸 수 없다. 새 기기의 라벨 있는 피험자로 미세조정하면 5명으로 4.06°, 11명으로 3.32°, 24명으로 2.83°에 이른다. 원본 기기 모델의 이점은 24명과 55명 사이에서 사라진다.

## 질문

한 기기에서 학습한 모델이 카메라 구성이 다른 기기로 얼마나 옮겨가는가? 새 기기에 라벨 있는 데이터가 얼마나 필요한가? `research.md` 6절의 세 번째 성공 기준은 라벨 양과 오차의 관계를 곡선으로 내놓는 것이다. Phase 5는 새 기기의 라벨 있는 피험자 수 N에 따른 오차 곡선으로 답한다([kickoff](../../reports/phase5/device-transfer-kickoff.md)).

## 설정

- 원본 기기. Project Aria Gen 1 글래스, `data/cache/nymeria/240x320s12`다. 236명 중 180명으로 학습하고 20명을 검증에, 36명을 테스트에 둔다(`split_seed = 0`). 피험자마다 라벨 출처를 하나로 두려고 개인 보정 gaze가 있는 행만 쓴다. 학습 174,992쌍, 검증 18,020쌍, 테스트 31,648쌍이다. 라벨은 Meta 모델의 출력이고, 피험자가 실제로 본 타깃이 아니다.
- 대상 기기. VRGaze, `data/cache/vrgaze/r200s2`다. 공식 테스트 7명, 검증 6명, 학습 55명으로 [01](01-supervised-baseline.md)과 같다. 대상의 모든 오차는 화면 타깃 기반 라벨에 대한 값이다.
- 두 기기의 영상 맞춤. Nymeria 프레임을 0.8333배로 줄여 200×267로 만들고 좌우를 33열씩 잘라 200×200으로 맞춘다. 좌우 반전은 하지 않는다(view `s0833`). 이 선택은 VRGaze 검증 피험자 6명의 라벨로 했다. 실행 전에 라벨 없이 적어 둔 선택은 좌우 반전(`f0833`)이었고 틀렸다.
- 모델과 학습. `GazeNet`(ResNet-18, 11,171,779개), 배치 128쌍, 누적 없음이다. 원본 모델은 10,000 스텝이고 Nymeria 검증으로 가장 좋은 지점을 고른다. 곡선의 실행은 N과 상관없이 6,000 스텝, learning rate 1e-3이고 마지막 스텝을 쓴다.
- 조건. (1) 원본 모델을 Nymeria의 처음 보는 36명에 적용한다. (2) 적응 없이 VRGaze에 적용한다. (3) 라벨 없는 VRGaze 영상으로 AdaBN, 또는 self-training 뒤 AdaBN을 한다. (4) VRGaze 학습 피험자 N명의 라벨로 원본 모델을 미세조정한다. (5) 같은 N명으로 처음부터 학습한다. N은 1, 2, 5, 11, 24, 55다. seed마다 피험자를 겹쳐 뽑고, 같은 seed의 (4)와 (5)는 같은 피험자를 쓴다. 반대 방향(VRGaze에서 Nymeria로)도 쟀다.
- 실행 전에 정한 것. 2026-12-03 18:45 KST, 첫 GPU 실행 전에 계획, 기대치, 판정 규칙을 적고 코드와 파일럿 설정을 해시로 고정했다. 규칙 4는 라벨 없는 적응이 모든 seed에서 (2)보다 낮아야 개선으로 본다. 규칙 5는 모든 seed에서 미세조정이 처음부터 학습보다 낮으면 그 N에서 원본이 돕는다고 보고, 그 뒤로 한 번도 돕지 않는 가장 작은 N을 N\*로 둔다. 설정은 21:42, 00:27, 02:28에 각각 그 실행 전에 해시로 고정했다.
- 보정. 9프레임 보정은 [07](07-teacher-adaptation.md)과 같은 정의이고 별개의 조건이다.
- 의존 자산. 미세조정과 적응 조건은 Nymeria(CC BY-NC 4.0, 비상업)와 VRGaze(라이선스 없음)에 모두 의존한다. 처음부터 학습한 조건은 VRGaze에만 의존한다. 조건 (1)과 반대 방향의 처음부터 학습은 Nymeria만으로 학습하고 채점하지만, VRGaze 검증 라벨로 고른 view를 쓴다.

![카메라 방향 점검](../images/camera-side-check.jpg)

그림. 이 실험의 작업자가 카메라 방향을 확인한 그림이다. 라벨로 고른 slot 0(왼쪽 눈) 실제 프레임이다. 1줄은 Nymeria에서 시선이 +20°보다 피험자의 왼쪽(+x)인 프레임, 2줄은 Nymeria에서 -20°보다 오른쪽(-x)인 프레임이다. 3줄과 4줄은 VRGaze에서 같은 조건의 프레임이다. 두 데이터셋 모두 왼쪽 눈이 +x(관자놀이 쪽)를 볼 때 홍채가 둥글고 정면으로 보이고, -x를 볼 때 돌아간다. 작업자는 이 그림으로 Aria Gen 1의 눈 카메라도 VRGaze처럼 관자놀이 쪽에 있다고 판단했다. 이 점검은 `f0833`과 `s0833`의 검증 점수를 본 뒤에 했다. 출처는 `data/_scratch/device-transfer/side_check.png`이고 JPEG로 다시 저장했다. 렌더는 없다. Nymeria 프레임은 CC BY-NC 4.0이고 VRGaze 프레임에는 라이선스가 없다.

## 결과

테스트 피험자 7명, `label_ok`, 프레임 중앙값 (°), seed 3개. 출처는 [report.md Phase 5 결과](../../report.md#phase-5-결과-기기-간-전이)다.

| 조건 | 보정 없음 | 9프레임 보정 |
| --- | ---: | ---: |
| 원본 모델을 Nymeria의 처음 보는 36명에 적용. Meta 모델 라벨 기준 | 2.52 ± 0.04 | 1.66 ± 0.00 |
| 적응 없음: 원본 모델을 VRGaze에 그대로 적용 | 12.73 ± 0.57 | 4.68 ± 0.46 |
| 라벨 없는 VRGaze 영상으로 AdaBN | 19.04 ± 0.04 | 4.81 ± 0.24 |
| 라벨 없는 VRGaze 영상으로 self-training | 14.70 ± 1.20 | 3.77 ± 0.10 |
| 참조: 정면만 찍기 | 18.63 | |
| 참조: Phase 1 지도학습 기준선 | 2.84 ± 0.13 | |

타깃 라벨이 있는 피험자 수 N에 따른 오차, 보정 없음:

| N | 1 | 2 | 5 | 11 | 24 | 55 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nymeria 모델에서 미세조정 | 8.35 ± 1.68 | 7.33 ± 1.54 | 4.06 ± 0.43 | 3.32 ± 0.19 | 2.83 ± 0.53 | 2.49 ± 0.20 |
| 처음부터 학습 | 13.20 ± 2.94 | 10.55 ± 1.37 | 5.77 ± 0.35 | 4.64 ± 0.32 | 3.47 ± 0.56 | 2.48 ± 0.02 |

같은 실행의 9프레임 보정 뒤 값:

| N | 1 | 2 | 5 | 11 | 24 | 55 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nymeria 모델에서 미세조정 | 4.24 ± 0.43 | 3.43 ± 0.15 | 2.42 ± 0.20 | 1.97 ± 0.05 | 1.66 ± 0.01 | 1.52 ± 0.01 |
| 처음부터 학습 | 5.93 ± 1.40 | 4.75 ± 0.27 | 2.96 ± 0.24 | 2.23 ± 0.13 | 1.85 ± 0.01 | 1.69 ± 0.00 |

![타깃 라벨 양에 따른 오차 곡선](../images/device-transfer-curve.png)

그림. 보정 없는 테스트 프레임 중앙값을 라벨 있는 VRGaze 학습 피험자 수 N(로그 축)에 대해 그렸다. 파랑은 Nymeria 모델에서 미세조정(`transfer_finetune`), 빨강은 처음부터 학습(`transfer_scratch`)이고, 오차 막대는 seed 3개의 표준편차다. 초록 점선은 Phase 1 지도학습 기준선, 보라 점선은 적응 없는 원본 모델이다. 출처는 Phase 5 작업자가 Pillow로 그린 [`reports/phase5/device-transfer-curve.png`](../../reports/phase5/device-transfer-curve.png)이고 그대로 복사했다. 조정자는 이 그림이 표와 맞는다고 확인했다. 수치는 Nymeria(CC BY-NC 4.0)와 VRGaze(라이선스 없음)에 의존한다.

반대 방향, VRGaze에서 Nymeria로. 모든 오차는 Meta 모델 라벨에 대한 값이고, Nymeria 테스트 36명에서 쟀다. 출처는 [device-transfer](../../reports/phase5/device-transfer.md)다.

| 조건 | 보정 없음 | 9프레임 보정 |
| --- | ---: | ---: |
| Phase 1 VRGaze 모델을 그대로 적용 | 22.13 ± 2.65 | 10.56 ± 0.17 |
| 같은 모델, 라벨 없는 Nymeria로 AdaBN | 21.06 ± 0.18 | 10.22 ± 0.18 |
| N = 1, VRGaze 모델에서 미세조정 / 처음부터 | 10.22 ± 2.57 / 12.71 ± 3.12 | 5.34 ± 0.68 / 7.09 ± 1.10 |
| N = 5, 미세조정 / 처음부터 | 4.86 ± 0.72 / 6.29 ± 1.20 | 2.93 ± 0.17 / 3.49 ± 0.27 |
| N = 24, 미세조정 / 처음부터 | 3.00 ± 0.09 / 3.28 ± 0.17 | 2.05 ± 0.02 / 2.11 ± 0.03 |
| 참조: Nymeria 학습 라벨의 평균 방향 | 14.26 | |

## 의미

출처는 [report.md의 질문 3 답](../../report.md#3-한-기기에서-학습한-모델이-다른-카메라-구성으로-얼마나-옮겨가는가)과 [Phase 5 결과](../../report.md#phase-5-결과-기기-간-전이)다.

- 그대로 옮기면 쓸 수 없다. 적응 없이 12.73°이고, 정면만 찍는 18.63°보다 조금 낫다. 출력이 눈을 따라가기는 한다(상관 yaw 0.97, pitch 0.92). 다만 출력 폭이 실제의 0.58배와 0.44배이고 pitch가 11.1° 낮게 치우친다. Nymeria 학습 라벨의 평균 pitch는 -18.4°, VRGaze는 +0.5°다.
- 이 좁은 출력 폭은 라벨 크기 때문이 아니다. 후속 시험 [10](10-label-scale.md)이 검증 쪽에서 두 방향의 출력 폭을 곱해 yaw 0.20, pitch 0.11을 얻었다. 라벨 크기만 다르다면 1에 가까워야 한다. 0.58과 0.44는 테스트 쪽 값이고, 같은 모델의 검증 쪽 값은 0.53과 0.39다.
- 라벨 없는 타깃 영상만으로는 고쳐지지 않는다. AdaBN은 19.04°로 나빠진다. 예측 pitch의 평균이 -10.2°에서 -17.3°로 옮겨 간다. 특징 통계를 원본에 맞추면 평균 출력도 원본 라벨의 평균으로 끌려간다는 해석은 작업자의 추론이다. self-training은 보정 없이 14.70°이고 yaw 출력 폭이 0.58에서 0.20으로 준다. 보정 뒤에는 3.77°로 적응 없음(4.68°)보다 낫다. [07](07-teacher-adaptation.md)과 같은 모습이다.
- 타깃 라벨이 조금이라도 있으면 원본 모델이 큰 도움이 된다. 보정 없는 조건에서 미세조정은 N이 1부터 24까지 모든 seed에서 처음부터 학습한 것보다 낮다. 격차는 N이 1일 때 4.85°, 24일 때 0.64°다.
- 원본 모델의 이점은 24명과 55명 사이에서 사라진다(규칙 5로 N\* = 55). 55명에서는 2.49° 대 2.48°다. 이 판정은 테스트에서 seed 셋 중 하나에 달려 있다(seed별 차이 +0.16°, -0.23°, +0.03°). 검증 피험자, 고정 응시 프레임, 9프레임 보정에서는 55명에서도 원본이 모든 seed에서 낮다. 보정 조건에서는 55명에서 0.17 ± 0.02° 차이다.
- 새 기기에 필요한 수집량의 근거. 보정 없이 피험자 5명의 라벨로 4°, 11명으로 3.3°, 24명으로 2.8°에 도달한다. 11명까지는 원본 모델이 라벨 있는 피험자를 두 배로 늘린 것 이상의 가치가 있다. 작업자는 이 문장을 격자 점에서 끌어낸 추론으로 표시했다. 미세조정 5명(4.06°)이 처음부터 11명(4.64°)보다 낮고, 미세조정 11명(3.32°)이 처음부터 24명(3.47°)보다 낮다.
- 보정 조건. 사용자별 9프레임 보정을 더하면 적응 없이 4.68°, 피험자 5명으로 2.42°, 55명으로 1.52°다.
- 영상 맞춤에 타깃 라벨을 썼다. 따라서 "적응 없음"과 라벨 없는 적응의 수치는 타깃 라벨을 조금 본 값이다. 라벨 없이 적은 `f0833`으로는 적응 없음이 19.53 ± 0.52°, AdaBN이 23.11 ± 0.13°, self-training이 23.77 ± 0.90°다. 라벨 없이 반전 여부를 가리는 점검은 사후에 찾았다. 왼쪽 눈과 오른쪽 눈의 예측 yaw 상관이 반전하지 않으면 +0.57~+0.68, 반전하면 -0.60~-0.67이다.
- 반대 방향도 같다. N이 1, 5, 24일 때 미세조정이 처음부터 학습한 것보다 모든 seed에서 낮다. 전이는 대칭이 아니다. 라벨 없이 Nymeria 모델은 VRGaze를 상관 0.97과 0.92로 읽고, VRGaze 모델은 Nymeria를 0.74와 0.38로 읽는다. 원인(학습 피험자 수, 라벨 종류, 정방향에 맞춘 view)은 가리지 않았다.
- 처음부터 학습한 55명(2.48 ± 0.02°)은 Phase 1 기준선(2.84 ± 0.13°)보다 낮다. 검증에서는 순서가 뒤집힌다(5.44° 대 4.9°). 작업자는 이 차이를 두 피험자 집단 사이의 잡음과 Phase 1의 에폭 선택 효과로 읽었다(추론).
- 원본 모델의 Nymeria 테스트 오차 2.52°는 Meta 모델 라벨에 대한 값이다. Nymeria의 개인 보정 라벨과 일반 라벨은 중앙값 1.93° 다르다. 작업자는 모델이 Meta의 두 라벨 세트가 서로 맞는 정도만큼 Meta의 라벨을 재현한다고 읽었다(추론).

## 확인한 것

- 조정자는 곡선의 두 행 12개 값과 적응 없음, AdaBN, self-training의 보정 없는 값을 저장된 예측과 캐시 라벨에서 직접 다시 계산했고 모두 일치했다. 실행 36개 모두에서 학습 피험자가 테스트 7명, 검증 6명과 겹치지 않는다. 그림을 직접 봤고 표와 맞는다. `tests/test_transfer.py`의 10개가 통과한다. 9프레임 보정 값, 반대 방향, 출력 폭과 상관은 작업자의 측정이고 다시 재지 않았다([report.md](../../report.md#phase-5-결과-기기-간-전이)).
- 작업자는 실행 96개가 모두 `exit 0`으로 끝났고, `near_gaze/transfer.py`와 해시를 붙인 설정 19개가 실행 전에 기록한 SHA-256과 지금도 같다는 것을 확인했다. 대상 라벨만 다른 두 캐시가 `none`, `adabn`, `selftrain`에서 같은 가중치를 내는지 보는 테스트가 있다. 전체 테스트 141개가 통과했다.
- 실행 기록. 배치 128쌍, 누적 없음. 원본 모델은 10,000 스텝에 10.2분, peak VRAM 3.88 GiB다. 곡선 실행 하나는 6,000 스텝에 5.85분, 3.85 GiB다. self-training은 4,000 스텝에 4.85분, 3.61 GiB다. 각 실행이 GPU lock을 한 번씩 잡았다. 실행 96개에 GPU 8.39시간을 썼다.

## 재실행

```
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_source.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_adabn.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_selftrain.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_finetune.toml --seed 0 --n 5
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_scratch.toml --seed 0 --n 5
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_reverse_none.toml --seed 0
uv run --no-sync python -m near_gaze.transfer table runs/transfer_source runs/transfer_adabn runs/transfer_selftrain --item target:test
uv run --no-sync python -m near_gaze.transfer curve runs/transfer_finetune runs/transfer_scratch --item target:test --mask label_ok
```

학습 명령은 seed 0, 1, 2와 N = 1, 2, 5, 11, 24, 55에 대해 돌리고, `scripts/gpu.sh`를 앞에 붙인다. 표와 그림 명령은 GPU가 필요 없다. 보정, 고정 응시 프레임, 반대 방향 곡선은 `PYTHONPATH=. uv run --no-sync python data/_scratch/device-transfer/scripts/extra.py`가 출력한다.

## 보고서와 실행 폴더

- 보고서: [device-transfer](../../reports/phase5/device-transfer.md), [kickoff](../../reports/phase5/device-transfer-kickoff.md), Nymeria 캐시는 [nymeria 어댑터](../../reports/phase1/nymeria.md)
- 설정: [`configs/transfer_source.toml`](../../configs/transfer_source.toml), [`configs/transfer_adabn.toml`](../../configs/transfer_adabn.toml), [`configs/transfer_selftrain.toml`](../../configs/transfer_selftrain.toml), [`configs/transfer_finetune.toml`](../../configs/transfer_finetune.toml), [`configs/transfer_scratch.toml`](../../configs/transfer_scratch.toml), 반대 방향은 `configs/transfer_reverse_*.toml`, 라벨 없이 적은 view는 `configs/transfer_prior_*.toml`
- 실행 폴더: `runs/transfer_source/`, `runs/transfer_adabn/`, `runs/transfer_selftrain/`, `runs/transfer_finetune/`, `runs/transfer_scratch/`, `runs/transfer_reverse_*`, `runs/transfer_prior_*`, view 시험 `runs/transfer_pilot*`, learning rate 시험 `runs/transfer_lr_*` (로컬 링크 `runs` 아래, git에는 없다)
