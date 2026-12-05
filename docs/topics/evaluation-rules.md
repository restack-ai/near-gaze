# 평가 규칙

모든 실험은 같은 규칙으로 채점한다. 피험자 단위로 나누고, 검증 피험자에서 개발하고, 실행 전에 글로 고정한 설정만 테스트 피험자로 채점한다. 사용자별 보정을 거친 수치는 언제나 별개의 조건이다. 규칙의 원본은 [`research.md`](../../research.md) 5절과 [shared-rules](../../reports/shared-rules.md)다.

## 피험자 분할

- VRGaze에는 학습 피험자 61명과 공식 테스트 피험자 7명이 있다. 테스트 7명은 id006, id012, id018, id103, id225, id226, id229다([vrgaze 어댑터](../../reports/phase1/vrgaze.md)).
- 학습 61명 중 6명을 검증으로 뺀다. `val_subjects = 6`, `split_seed = 0`이고, 검증 6명은 id003, id022, id025, id037, id202, id214다. 나머지 55명으로 학습한다. 모든 실험이 같은 분할을 쓴다([train-eval](../../reports/phase1/train-eval.md)).
- 같은 피험자의 프레임과 같은 녹화 세션의 프레임은 한쪽에만 둔다. 분할 테스트가 어떤 피험자나 세션도 두 쪽에 행을 갖지 않는지 확인한다.
- 합성 데이터에서는 머리 하나가 피험자 하나다. S-General은 머리 7, 12, 15, 18로 에폭을 고르거나 평가한다. Swirski 파일럿은 머리가 하나라서 프레임 번호를 10으로 나눈 나머지를 "피험자"로 둔다. MPFB는 머리 하나가 피험자 하나다.
- Nymeria에는 공식 테스트 분할이 없다. Phase 5는 `split_seed = 0`으로 236명을 학습 180명, 검증 20명, 테스트 36명으로 나눴다([device-transfer](../../reports/phase5/device-transfer.md)).
- Phase 5의 라벨 피험자 N명은 seed마다 55명의 순열에서 앞의 N명을 뽑는다. 한 seed 안에서 N이 커지면 앞의 피험자를 포함하고, 미세조정과 처음부터 학습이 같은 피험자를 쓴다.

## 개발과 채점

- 개발은 검증 6명에서 한다. 테스트 7명은 채점 전에 글로 고정한 설정으로만 채점한다([shared-rules](../../reports/shared-rules.md)).
- 각 작업자는 첫 GPU 실행 전에 조건별 기대치와 결과를 결정으로 바꾸는 규칙을 보고서에 적었다. 설정 파일은 SHA-256으로 고정했고, 작업자와 조정자가 실행 뒤에 해시를 대조했다.
- 실행 전에 적지 않은 비교를 나중에 더할 때는 그 사실과 시각을 적는다. 예를 들어 Phase 3의 9프레임 보정 조건은 검증 결과를 본 뒤, 테스트 점수를 보기 전에 정의했다([07](../experiments/07-teacher-adaptation.md)).
- 진단 실험은 검증 피험자에서만 채점한다. 하네스는 진단 설정이 테스트 피험자를 이름으로 부르면 거부한다([synthetic-baseline](../../reports/phase2/synthetic-baseline.md)).

## 실제 라벨이 닿지 않는 조건

실제 라벨을 쓰지 않는다고 하는 조건에서는 실제 gaze 라벨이 학습에도 모델 선택에도 닿지 않는다. 라벨에서 나온 마스크(`label_ok`, `static`)도 쓰지 않는다. 라벨만 다른 두 캐시로 학습해 가중치가 같은지 보는 테스트가 각 모듈에 있다.

| 모듈 | 테스트 | 출처 |
| --- | --- | --- |
| `near_gaze/train.py` | 평가 캐시의 라벨이 optimizer와 에폭 선택에 닿지 않는다 | [synthetic-baseline](../../reports/phase2/synthetic-baseline.md) |
| `near_gaze/teacher.py` | 실제 라벨은 지도학습 모델에만 닿는다 | [teacher-adaptation](../../reports/phase3/teacher-adaptation.md) |
| `near_gaze/student.py` | 라벨 없는 경로는 실제 라벨이 달라도 같은 student를 낸다 | [student-distillation](../../reports/phase4/student-distillation.md) |
| `near_gaze/transfer.py` | 대상 라벨이 달라도 `none`, `adabn`, `selftrain`이 같은 가중치를 낸다 | [device-transfer](../../reports/phase5/device-transfer.md) |
| `tests/test_mpfb.py` | 학습 설정이 렌더 캐시만 읽고, VRGaze는 평가 캐시로만 연다. 생김새 요인의 학습 설정도 실제 라벨을 읽지 않고 검증 6명만 채점한다 | [mpfb-heads](../../reports/phase2/mpfb-heads.md), [appearance-gap](../../reports/followup/appearance-gap.md) |

작업자들은 코드를 일부러 고장 내서 이 테스트들이 실패하는 것을 확인했다.

예외는 보고서에 적혀 있다. 렌더 카메라를 맞출 때와 렌더된 눈의 기하를 잴 때 학습 피험자의 라벨을 사후 점검에 썼고([03](../experiments/03-matched-render-pilot.md), [06](../experiments/06-eye-geometry.md)), Phase 5의 영상 맞춤은 검증 피험자의 라벨로 골랐다([09](../experiments/09-device-transfer.md)).

## 지표

- 오차는 예측과 라벨 사이의 각도(°)다. 양안 예측은 눈 slot별 예측의 평균을 정규화한 값이다.
- 프레임 기준 50, 75, 95 백분위를 보고하고, 본문의 대표값은 프레임 중앙값(50 백분위)이다.
- E50U50, E75U75, E90U90은 DistillGaze의 정의를 따른다(arXiv 2604.02509, 4.3절). 피험자마다 프레임 오차의 q 백분위를 구하고, 그 값들의 피험자 사이 q 백분위를 구한다. 정의는 [`near_gaze/metrics.py`](../../near_gaze/metrics.py)에 있고, 두 수준을 바꾸거나 합치면 실패하는 테스트가 있다([train-eval](../../reports/phase1/train-eval.md)).
- 피험자별 중앙값의 최솟값과 최댓값도 함께 낸다.
- VRGaze는 `label_ok`(테스트 58,295쌍)와 고정 응시 구간 `static&label_ok`(테스트 987쌍)에서 채점한다.
- 테스트 피험자가 7명뿐이라 U75와 U90은 한두 사람의 값에 좌우된다([report.md](../../report.md#지도학습-기준선-vrgaze)).

## 출력 폭, 상관, 진단 열

- 출력 폭(gain)은 피험자 안에서 실제 yaw(pitch)가 1° 움직일 때 예측 yaw(pitch)가 움직이는 각도다. 상관은 피험자 안의 상관이다. 둘 다 `evaluate breakdown`이나 `teacher score`가 계산한다.
- VRGaze에서 출력 폭 1은 완벽한 모델의 값이 아니다. VRGaze 라벨이 눈의 회전을 크게 적으므로, 회전을 완벽하게 읽는 모델의 VRGaze 출력 폭은 yaw 0.85, pitch 0.83쯤이다(추론한 추정). 보고된 출력 폭은 모두 측정한 그대로이고 이 값으로 다시 나누지 않았다([10](../experiments/10-label-scale.md), [report.md](../../report.md#vrgaze-라벨의-크기)).
- "오프셋 제거", "공유 선형 사상과 피험자 오프셋 제거" 같은 열은 채점하는 프레임에서 바로 맞춘 값이다. 보정 결과가 아니라 진단이다. 모델 출력이 무엇을 담고 있는지 보여 줄 뿐이다([synthetic-baseline](../../reports/phase2/synthetic-baseline.md)).

## 사용자별 보정은 별개의 조건이다

- 9프레임 보정의 정의는 [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)에 있다. 피험자마다 `label_ok` 프레임 9장을 무작위로 뽑아, 예측 yaw와 pitch를 라벨로 옮기는 2×3 affine 사상(숫자 6개)을 맞춘다. 그 피험자의 나머지 `label_ok` 프레임으로 채점하고, 20번 뽑아 평균한다. 오프셋만 맞추는 변형(숫자 2개)도 있다.
- 보정 수치는 언제나 따로 열이나 표를 둔다. 보정 없는 수치와 같은 열에 놓지 않는다. Phase 4는 이 정의를 다시 구현해 Phase 3 수치를 소수 둘째 자리까지 재현했고([student-distillation](../../reports/phase4/student-distillation.md)), Phase 5도 같은 보정을 썼다([device-transfer](../../reports/phase5/device-transfer.md)).
- 운영자는 사용자별 보정을 받아들일지 아직 정하지 않았다([report.md 결정 기록](../../report.md#결정-기록)).
- 논문의 수치도 보정 뒤의 값이다. DistillGaze의 모든 수치는 9프레임 보정 뒤의 값이고, GazeShift 논문의 VRGaze 수치는 사람별 보정 뒤의 값이다. 이 수치는 이 프로젝트의 보정 조건 옆에만 놓는다([Phase 0 vrgaze](../../reports/phase0/vrgaze.md), [07](../experiments/07-teacher-adaptation.md)).

## seed

- 모든 수치에 seed 3개 이상의 평균과 표본 표준편차를 붙인다([shared-rules](../../reports/shared-rules.md)).
- 예외는 해당 수치 옆에 적었다. 결정적인 선형 probe는 실행 하나다. 정면만 찍는 상수 예측은 seed가 없다. 머리 수 곡선의 머리 1개 점은 seed 5개다. 일부 진단(파일럿의 프레임 수 점, 라벨 배율 실행, student 폭 비교, ViT-B 지도학습 참조)은 seed 하나다. [11](../experiments/11-appearance-gap.md)의 선명도 요인은 seed 5개다. [10](../experiments/10-label-scale.md)은 학습이 없고, 구간은 피험자에 대한 bootstrap 4,000번에서 나온다.
- seed는 초기화, 증강, 데이터 순서를 바꾼다. 검증 피험자는 고정이다. 따라서 seed 편차는 학습의 잡음을 재고 피험자 표본의 잡음은 재지 않는다([train-eval](../../reports/phase1/train-eval.md)).

## 성공 기준

`research.md` 6절의 상대 기준을 각 작업자가 실행 전에 판정 규칙으로 바꿨다.

| 기준 | 판정 규칙 | 결과 |
| --- | --- | --- |
| (c)가 (b)보다 처음 보는 피험자에서 일관되게 낮다 | 테스트에서 모든 (c) seed가 모든 (b) seed보다 낮다 | 보정 없이는 미충족, 9프레임 보정에서는 충족([07](../experiments/07-teacher-adaptation.md)) |
| student 중앙값이 teacher 대비 15% 이내 | seed마다 student 대 teacher 비율이 1.15 이하 | 라벨 없는 경로에서 둘 다 충족([08](../experiments/08-student-distillation.md)) |
| 라벨 양과 오차의 관계를 곡선으로 | 모든 seed에서 미세조정이 처음부터 학습보다 낮으면 그 N에서 원본이 돕는다 | 곡선 제시, N\* = 55([09](../experiments/09-device-transfer.md)) |
