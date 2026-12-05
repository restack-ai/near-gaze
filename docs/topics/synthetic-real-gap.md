# 합성 영상과 실제 영상 사이의 격차

합성 렌더로만 학습한 모델은 실제 VRGaze 눈을 따라가기는 하지만 출력이 실제 시선 범위의 절반에 못 미치게 움직인다. 카메라 시점, 머리 수, 프레임 수, 밝기, 눈꺼풀, 눈의 기하, 사전학습 backbone, 라벨 없는 실제 영상, 그리고 선명도, 반사점, 홍채와 흰자의 대비, 잡음을 차례로 바꿨다. 어느 것도 출력 폭을 넓히지 못했다. VRGaze 라벨이 눈의 회전을 크게 적는다는 것도 확인했지만, 그것은 격차의 일부만 설명한다. 라벨 없는 합성 경로는 이것으로 닫혔다. 측정으로 확인한 해결책은 사용자별 9프레임 보정뿐이고, 그것은 별개의 조건이다.

## 시도한 순서

검증 열은 VRGaze 검증 6명, 테스트 열은 테스트 7명이다. 모두 두 눈, `label_ok`, 보정 없는 프레임 중앙값이다. 참조로 실제 라벨 지도학습은 테스트 2.84 ± 0.13°, 정면만 찍기는 검증 18.56°, 테스트 18.63°다.

| 순서 | 시도 | 검증 (°) | 테스트 (°) | yaw 출력 폭 | 배제한 것 | 페이지 |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 1 | 공개 합성 세트 S-General, 머리 20개, 다른 시점 | 17.12 ± 0.55 | 16.84 ± 0.34 | 0.20 (검증) | 덜 학습된 모델, 오프셋, 세트 안의 필터와 증강, 카메라 roll | [02](../experiments/02-synthetic-baseline.md) |
| 2 | S-General에서 학습 머리 수 1~20개 | 합성 머리에서만 잼 | 합성 머리에서만 잼 | | 머리 수는 시점 차이보다 작은 문제 | [04](../experiments/04-head-count.md) |
| 3 | VRGaze 카메라를 맞춘 Swirski 머리 1개 | 13.89 ± 0.25 | | 0.36 | 프레임 수, 동공 이동 배율 | [03](../experiments/03-matched-render-pilot.md) |
| 4 | 같은 카메라로 MPFB 머리 16개, 3,200장 | 14.33 ± 0.61 | | 0.37 | 머리 수, 잘린 밝은 화소, 시선을 따라가는 눈꺼풀 | [05](../experiments/05-mpfb-heads.md) |
| 4 | MPFB 머리 16개, 16,000장 | 13.53 ± 0.15 | | 0.37 | | [05](../experiments/05-mpfb-heads.md) |
| 5 | MPFB 눈을 해부학 값에 맞춤 | 13.71 ± 0.46 | | 0.35 | 렌더된 눈의 기하 | [06](../experiments/06-eye-geometry.md) |
| 6 | DINOv2 ViT-B, 파일럿 렌더로 미세조정 (b) | | 12.24 ± 0.12 | 0.45 (테스트) | | [07](../experiments/07-teacher-adaptation.md) |
| 6 | 같은 backbone에 라벨 없는 실제 영상 (c) | | 14.07 ± 1.48 | 0.32 (테스트) | 라벨 없는 실제 영상으로 출력 폭 넓히기 | [07](../experiments/07-teacher-adaptation.md) |
| 7 | VRGaze 라벨의 크기를 라벨 없이 잼. 학습 없음 | | | 렌더 모델 0.35~0.39, 회전 기준 0.41~0.46 (검증) | 라벨 크기가 격차의 주원인이라는 가설. 격차의 6분의 1쯤이다 | [10](../experiments/10-label-scale.md) |
| 8 | MPFB 16,000장, 선명도를 맞춤 | 13.01 ± 0.45 | | 0.39 | 선명도 | [11](../experiments/11-appearance-gap.md) |
| 8 | 반사점 고리를 넣음 | 13.52 ± 0.31 | | 0.39 | 반사점 고리 | [11](../experiments/11-appearance-gap.md) |
| 8 | 홍채와 흰자의 대비를 맞춤 | 13.77 ± 0.55 | | 0.39 | 홍채와 흰자의 대비 | [11](../experiments/11-appearance-gap.md) |
| 8 | 잡음을 맞춤 | 13.91 ± 0.67 | | 0.34 | 잡음 | [11](../experiments/11-appearance-gap.md) |

출처는 [report.md Phase 2 결과](../../report.md#phase-2-결과-합성-데이터), [Phase 3 결과](../../report.md#phase-3-결과-teacher-적응), [후속 시험](../../report.md#후속-시험)과 각 슬라이스 보고서다. yaw 출력 폭의 S-General 값은 [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)의 검증 표, ViT-B 값은 [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)의 테스트 표에서 가져왔다. 7행의 출력 폭은 Phase 2 파일럿과 MPFB 세트의 값을 [label-scale](../../reports/followup/label-scale.md)이 검증 쪽에서 다시 읽은 것이다. 8행의 "배제한 것"은 각 통계 하나씩이고, 생김새 차이 전체가 아니다.

## 각 단계에서 배운 것

1. 공개 합성 세트는 출발점이 못 된다([02](../experiments/02-synthetic-baseline.md)). 학습에서 뺀 합성 머리에서는 3.9~4.1°라서 덜 학습된 모델이 아니다. 피험자별 오프셋을 빼도 15.17°가 남는다. 출력은 실제 yaw의 27%만 따라가고 pitch는 따라가지 않는다. 카메라가 아래에 있는 프레임만 쓰기, 안경 빼기, 증강 바꾸기는 모두 seed 편차 안이다.
2. 머리 하나의 비용은 합성 머리 사이에서 약 2°다([04](../experiments/04-head-count.md)). VRGaze에서의 격차 16.8°보다 훨씬 작아서, 카메라 시점을 맞추는 일이 먼저다.
3. 카메라를 맞추면 pitch 신호가 생긴다([03](../experiments/03-matched-render-pilot.md)). pitch 상관이 0.11에서 0.71로 오른다. 하지만 출력 폭이 yaw 36%, pitch 23%에 그친다. 프레임을 800장에서 3,200장으로 늘려도 같다.
4. 머리 여러 개는 오프셋을 없애지만 출력 폭은 그대로다([05](../experiments/05-mpfb-heads.md)). yaw 출력 폭은 렌더러 두 종, 머리 1~80개, 3,200~16,000장, 밝기 맞춤, 눈꺼풀 방식을 바꿔도 0.36~0.42다. 출력을 누르는 원인은 지금까지 만든 모든 렌더가 공유한다.
5. 눈의 기하는 원인이 아니다([06](../experiments/06-eye-geometry.md)). 해부학 값에서 벗어나는 쪽은 실제 프레임이다. VRGaze의 동공은 라벨 1°당 해부학적 눈의 0.74~0.85배만 움직인다. 측정된 출력 폭 0.35~0.37이 되려면 약 0.45배의 요인이 더 필요하고, 기하를 바꾼 어떤 시도도 이 요인을 건드리지 못했다.
6. 사전학습 backbone과 라벨 없는 실제 영상도 출력 폭을 정하지 못한다([07](../experiments/07-teacher-adaptation.md)). 검증에서 ViT-S (b)는 13.93°, 처음부터 학습한 ResNet-18은 13.89°다. self-distillation은 출력이 눈을 따라가는 정도를 높이지만(ViT-B pitch 상관 0.86에서 0.94) 출력 폭은 오히려 조금 줄인다.
7. 라벨 크기는 격차의 일부만 설명한다([10](../experiments/10-label-scale.md)). 동공 타원에서 라벨 없이 잰 눈의 회전으로 보면, VRGaze 라벨 1°는 회전 약 0.85°(yaw)와 0.83°(pitch)다. 측정법의 치우침을 광선 추적 모델로 보정한 추정이므로 추론이다. 렌더 모델의 yaw 출력 폭은 라벨 기준 0.35~0.39에서 회전 기준 0.41~0.46으로 오를 뿐이다. 5단계에서 가리지 못한 두 후보 중 VRGaze 라벨이 회전을 크게 적는다는 쪽이 측정됐다. 이 측정은 회전 중심의 위치에 기대지 않는다(작업자의 기하 추론). 남은 요인은 영상의 차이다.
8. 생김새의 네 통계도 하나씩은 원인이 아니다([11](../experiments/11-appearance-gap.md)). 라벨 없는 이미지 통계 16개 중 가장 큰 차이 네 가지를 하나씩 실제 쪽에 맞췄고, yaw 출력 폭은 0.34~0.40에 머문다. 선명도만 오차를 낮춘다. seed 5개로 12.91 ± 0.43°이고, 출력 폭이 아니라 상관이 올라서다.

report.md는 Phase 3 뒤에 이를 "병목은 합성 데이터다. 머리 모델 하나짜리 렌더로 학습한 모델은 출력 폭이 실제 시선 범위의 절반에 못 미친다. 적응 방법은 출력이 눈을 따라가는 정도를 높이지만 출력 폭은 정하지 못한다"로 요약한다([report.md 질문 2](../../report.md#2-합성-데이터-라벨-없는-실제-영상-foundation-model-증류-레시피를-16gb-한-장으로-재현할-수-있는가)).

## 완벽한 모델의 출력 폭은 1이 아니다

VRGaze 라벨이 눈의 회전을 크게 적으므로, 회전을 완벽하게 읽는 모델도 VRGaze 라벨에 대한 출력 폭이 yaw 0.85, pitch 0.83쯤이다. 렌더 라벨은 렌더된 눈의 회전 각도이므로 렌더로 학습한 모델에 이 상한이 걸린다. Nymeria 라벨은 해부학 값의 약 5% 안에 있다([report.md VRGaze 라벨의 크기](../../report.md#vrgaze-라벨의-크기)).

- 실행 전에 적은 규칙으로는 pitch만 "크게 적는다"를 통과했다. yaw는 Nymeria와의 비가 0.93으로 기준 0.90에 못 미쳐 판정이 나지 않았고, 절대값과 치우침 범위로 결론을 냈다([10](../experiments/10-label-scale.md)).
- 이 상한은 [06](../experiments/06-eye-geometry.md)의 0.74~0.85보다 낫다. 회전 중심의 위치에 기대지 않기 때문이다([label-scale](../../reports/followup/label-scale.md)).
- 생김새 시험의 모든 세트는 yaw에서 이 상한의 0.40~0.47, pitch에서 0.14~0.23에 이른다([appearance-gap](../../reports/followup/appearance-gap.md)).
- 보고된 출력 폭과 오차는 모두 측정한 그대로다. 이 상한으로 다시 나누거나 VRGaze 라벨을 다시 맞추지 않았다.

## 압축은 양방향이다

한쪽 영상으로 학습한 모델은 다른 쪽 영상을 좁게 읽는다. 출처는 [report.md 렌더와 실제 영상의 생김새 차이](../../report.md#렌더와-실제-영상의-생김새-차이)와 [VRGaze 라벨의 크기](../../report.md#vrgaze-라벨의-크기)다.

- 렌더에서 실제로. MPFB 렌더로 학습한 모델은 실제 프레임을 동공 이동량이 예측하는 yaw 출력 폭의 0.51배로 읽는다.
- 실제에서 렌더로. 실제 VRGaze 라벨로 학습한 Phase 1 모델은 MPFB 렌더를 yaw 출력 폭 0.38로 읽는다. 렌더의 동공 이동량으로 보면 1.38이 나와야 하므로 0.28배다. 같은 모델이 실제 검증 프레임에서는 라벨의 0.91~0.93을 따라간다([11](../experiments/11-appearance-gap.md)).
- 기기 사이. Nymeria 모델의 VRGaze 출력 폭과 VRGaze 모델의 Nymeria 출력 폭을 곱하면 검증 쪽에서 yaw 0.20, pitch 0.11이다. 라벨 크기만 다르다면 1에 가까워야 한다([10](../experiments/10-label-scale.md)).
- 해석(추론). 특정 단서 하나가 빠져서 생기는 압축이 아니다. 입력이 학습 분포를 벗어나면 출력이 학습 평균 쪽으로 줄어드는 일반적인 현상과 맞는다. report.md는 이 문장을 해석(추론)으로 적는다.

## 보정은 이 격차를 메운다

9프레임 affine 보정은 출력 폭을 다시 맞춘다. 그래서 출력이 눈을 잘 따라가는 모델이 보정 뒤에 이긴다. ViT-B 테스트에서 (b)는 4.58 ± 0.29°, (c)는 3.12 ± 0.44°다. 오프셋만 보정하면 거의 나아지지 않는다. ViT-S에서 (b) 11.79°, (c) 13.58°다([07](../experiments/07-teacher-adaptation.md)). 보정은 사용자별 캘리브레이션이므로 별개의 조건이고, 운영자는 받아들일지 아직 정하지 않았다. label-scale 작업자는 VRGaze 라벨을 다시 맞춰도 보정 뒤 수치는 바뀌지 않는다고 적었다. 사용자별 affine 보정이 배율을 흡수하기 때문이다([label-scale](../../reports/followup/label-scale.md)).

## 기기 사이에서도 같은 모습이 나온다

Aria Gen 1에서 학습한 모델을 VRGaze에 그대로 옮겨도 출력은 눈을 따라가지만(상관 yaw 0.97, pitch 0.92) 출력 폭이 0.58배와 0.44배이고 pitch가 11.1° 낮게 치우친다. 라벨 없는 self-training은 Phase 3과 같은 모습으로, 보정 뒤에는 낫고 보정 없이는 나쁘다([09](../experiments/09-device-transfer.md)). 이 좁은 출력 폭도 라벨 크기 때문이 아니다([10](../experiments/10-label-scale.md)). 이 경우에는 새 기기의 라벨 있는 피험자 몇 명으로 미세조정하는 것이 측정된 해결책이다.

## 라벨 없는 합성 경로는 닫혔다

report.md의 결론은 다음과 같다. 카메라 맞춤, 머리 수, 프레임 수, 눈꺼풀, 밝기, 눈의 기하, 선명도, 반사점, 대비, 잡음을 하나씩 바꿨고 yaw 출력 폭은 0.34~0.42를 벗어나지 않았다. 라벨 없는 합성 경로로는 14° 안팎이 한계이고, 3° 안팎으로 가려면 사용자별 9프레임 보정이 필요하다([report.md 렌더와 실제 영상의 생김새 차이](../../report.md#렌더와-실제-영상의-생김새-차이)).

appearance-gap 작업자는 이후의 MPFB 세트에 카메라 흐림을 두라고 권고했다. 비용이 없고 보정 없는 오차를 0.62° 낮춘다. Phase 3 teacher와 Phase 4 student는 다시 돌릴 필요가 없다. 그 둘이 학습한 Swirski 파일럿은 선명도가 이미 실제 프레임과 같다([11](../experiments/11-appearance-gap.md)).

## 남은 질문

- 단순한 생김새 차이가 아니라면 무엇이 출력을 누르는가. 시험하지 않은 후보는 속눈썹과 눈썹(차이가 다섯 번째로 크다), 대비 세트에서 여전히 하얗게 잘리는 흰자, 피부 질감이다. 선명도와 반사점을 함께 맞추고 9프레임 보정 뒤에 채점하는 조합도 돌리지 않았다. 둘 다 상관을 올리고, 9프레임 보정은 상관이 높은 모델에 유리하다([appearance-gap](../../reports/followup/appearance-gap.md)).
- 라벨 없이 출력 폭을 정하는 방법. 생김새가 아니라 출력의 크기를 다루는 방법이다. 예를 들어 화면 타깃의 각도 배치 같은 기기에 대한 사실 하나로 예측의 퍼짐을 다시 맞출 수 있다. 시도하지 않았다. appearance-gap 작업자가 다음 시험으로 권했다([teacher-adaptation](../../reports/phase3/teacher-adaptation.md), [appearance-gap](../../reports/followup/appearance-gap.md)).
- VRGaze 라벨이 왜 크게 적히는가. 고정 타깃 라벨은 축마다 atan(k / 36.8)에 놓이고, 36.8을 주는 공개 자료는 없다. 작업자는 변환이 타깃 평면을 36.8 격자 간격에 두었는데 광학상으로는 약 43에 있다면 0.85가 나온다고 적었다. 43의 근거는 없는 추론이다. 저자만 답할 수 있고, 묻는 것은 운영자가 정할 일이다([label-scale](../../reports/followup/label-scale.md)).
- Nymeria의 yaw 0.88. 측정법의 치우침 범위의 낮은 끝에 있다. Meta 라벨이 yaw를 조금 크게 적는지, 측정법 때문인지 가리지 않았다([label-scale](../../reports/followup/label-scale.md)).
- 렌더된 카메라나 눈의 위치. 실제 라벨로 학습한 모델이 MPFB 렌더의 쉬는 시선을 pitch로 약 9° 높게 읽는다. 작업자는 이것이 생김새가 아니라 카메라나 눈의 배치를 가리킨다고 적고 손대지 않았다([appearance-gap](../../reports/followup/appearance-gap.md)). 렌더된 카메라가 VRGaze보다 낮고 관자놀이 쪽에서 덜 떨어져 있을 수 있다는 것도 동공 원형도의 변화 방향에서 끌어낸 추론이고 시험하지 않았다([eye-geometry](../../reports/phase2/eye-geometry.md)).
- 파일럿 렌더로 학습한 모델의 큰 pitch 오프셋(Phase 2 파일럿 -6.49°, Phase 3 약 -8°)은 원인을 찾지 못했다([matched-render-pilot](../../reports/phase2/matched-render-pilot.md), [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)).

렌더와 실제 프레임을 나란히 놓은 그림은 [02](../experiments/02-synthetic-baseline.md), [03](../experiments/03-matched-render-pilot.md), [05](../experiments/05-mpfb-heads.md), [06](../experiments/06-eye-geometry.md), [11](../experiments/11-appearance-gap.md)에 있다.
