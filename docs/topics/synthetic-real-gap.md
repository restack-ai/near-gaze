# 합성 영상과 실제 영상 사이의 격차

합성 렌더로만 학습한 모델은 실제 VRGaze 눈을 따라가기는 하지만 출력이 실제 시선 범위의 절반에 못 미치게 움직인다. 카메라 시점, 머리 수, 프레임 수, 밝기, 눈꺼풀, 눈의 기하, 사전학습 backbone, 라벨 없는 실제 영상을 차례로 바꿨고, 어느 것도 출력 폭을 넓히지 못했다. 남은 후보는 렌더와 실제 영상의 생김새 차이다(추론). 지금까지 측정으로 확인한 해결책은 사용자별 9프레임 보정뿐이고, 그것은 별개의 조건이다.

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

출처는 [report.md Phase 2 결과](../../report.md#phase-2-결과-합성-데이터)와 [Phase 3 결과](../../report.md#phase-3-결과-teacher-적응), 각 슬라이스 보고서다. yaw 출력 폭의 S-General 값은 [matched-render-pilot](../../reports/phase2/matched-render-pilot.md)의 검증 표, ViT-B 값은 [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)의 테스트 표에서 가져왔다.

## 각 단계에서 배운 것

1. 공개 합성 세트는 출발점이 못 된다([02](../experiments/02-synthetic-baseline.md)). 학습에서 뺀 합성 머리에서는 3.9~4.1°라서 덜 학습된 모델이 아니다. 피험자별 오프셋을 빼도 15.17°가 남는다. 출력은 실제 yaw의 27%만 따라가고 pitch는 따라가지 않는다. 카메라가 아래에 있는 프레임만 쓰기, 안경 빼기, 증강 바꾸기는 모두 seed 편차 안이다.
2. 머리 하나의 비용은 합성 머리 사이에서 약 2°다([04](../experiments/04-head-count.md)). VRGaze에서의 격차 16.8°보다 훨씬 작아서, 카메라 시점을 맞추는 일이 먼저다.
3. 카메라를 맞추면 pitch 신호가 생긴다([03](../experiments/03-matched-render-pilot.md)). pitch 상관이 0.11에서 0.71로 오른다. 하지만 출력 폭이 yaw 36%, pitch 23%에 그친다. 프레임을 800장에서 3,200장으로 늘려도 같다.
4. 머리 여러 개는 오프셋을 없애지만 출력 폭은 그대로다([05](../experiments/05-mpfb-heads.md)). yaw 출력 폭은 렌더러 두 종, 머리 1~80개, 3,200~16,000장, 밝기 맞춤, 눈꺼풀 방식을 바꿔도 0.36~0.42다. 출력을 누르는 원인은 지금까지 만든 모든 렌더가 공유한다.
5. 눈의 기하는 원인이 아니다([06](../experiments/06-eye-geometry.md)). 해부학 값에서 벗어나는 쪽은 실제 프레임이다. VRGaze의 동공은 라벨 1°당 해부학적 눈의 0.74~0.85배만 움직인다. 측정된 출력 폭 0.35~0.37이 되려면 약 0.45배의 요인이 더 필요하고, 기하를 바꾼 어떤 시도도 이 요인을 건드리지 못했다.
6. 사전학습 backbone과 라벨 없는 실제 영상도 출력 폭을 정하지 못한다([07](../experiments/07-teacher-adaptation.md)). 검증에서 ViT-S (b)는 13.93°, 처음부터 학습한 ResNet-18은 13.89°다. self-distillation은 출력이 눈을 따라가는 정도를 높이지만(ViT-B pitch 상관 0.86에서 0.94) 출력 폭은 오히려 조금 줄인다.

report.md는 이를 "병목은 합성 데이터다. 머리 모델 하나짜리 렌더로 학습한 모델은 출력 폭이 실제 시선 범위의 절반에 못 미친다. 적응 방법은 출력이 눈을 따라가는 정도를 높이지만 출력 폭은 정하지 못한다"로 요약한다([report.md 질문 2](../../report.md#2-합성-데이터-라벨-없는-실제-영상-foundation-model-증류-레시피를-16gb-한-장으로-재현할-수-있는가)).

## 보정은 이 격차를 메운다

9프레임 affine 보정은 출력 폭을 다시 맞춘다. 그래서 출력이 눈을 잘 따라가는 모델이 보정 뒤에 이긴다. ViT-B 테스트에서 (b)는 4.58 ± 0.29°, (c)는 3.12 ± 0.44°다. 오프셋만 보정하면 거의 나아지지 않는다. ViT-S에서 (b) 11.79°, (c) 13.58°다([07](../experiments/07-teacher-adaptation.md)). 보정은 사용자별 캘리브레이션이므로 별개의 조건이고, 운영자는 받아들일지 아직 정하지 않았다.

## 기기 사이에서도 같은 모습이 나온다

Aria Gen 1에서 학습한 모델을 VRGaze에 그대로 옮겨도 출력은 눈을 따라가지만(상관 yaw 0.97, pitch 0.92) 출력 폭이 0.58배와 0.44배이고 pitch가 11.1° 낮게 치우친다. 라벨 없는 self-training은 Phase 3과 같은 모습으로, 보정 뒤에는 낫고 보정 없이는 나쁘다([09](../experiments/09-device-transfer.md)). 이 경우에는 새 기기의 라벨 있는 피험자 몇 명으로 미세조정하는 것이 측정된 해결책이다.

## 남은 질문

- 남은 약 0.45배 요인의 정체. 후보는 렌더와 실제 영상의 생김새 차이다(추론). 조정자가 본 limbus 측정 그림에서 실제 프레임은 반사점 고리가 보이고 홍채와 흰자의 대비가 약하다. 렌더는 반사점 고리가 없고 홍채 무늬, 속눈썹, 흰자의 대비가 강하다([06](../experiments/06-eye-geometry.md)).
- 실제 쪽 0.74~0.85배의 원인. VRGaze 라벨이 눈의 회전을 크게 적고 있거나, 피험자들의 회전 중심이 문헌 표본보다 동공에 가깝다. 작업자는 실제 각막을 지나는 동공 원형도를 예측하는 모델 눈으로 가릴 수 있다고 적었고, 시도하지 않았다([eye-geometry](../../reports/phase2/eye-geometry.md)).
- 렌더된 카메라가 VRGaze보다 낮고 관자놀이 쪽에서 덜 떨어져 있을 수 있다. 동공 원형도의 변화 방향에서 끌어낸 추론이고 시험하지 않았다([eye-geometry](../../reports/phase2/eye-geometry.md)).
- 파일럿 렌더로 학습한 모델의 큰 pitch 오프셋(Phase 2 파일럿 -6.49°, Phase 3 약 -8°)은 원인을 찾지 못했다([matched-render-pilot](../../reports/phase2/matched-render-pilot.md), [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)).
- 라벨 없는 방법으로 출력 폭을 정하려면 기기에 대한 사실 하나가 필요하다. 예를 들어 보정 타깃의 각도 배치로 예측의 퍼짐을 다시 맞출 수 있다. 시도하지 않았다([teacher-adaptation](../../reports/phase3/teacher-adaptation.md)).

렌더와 실제 프레임을 나란히 놓은 그림은 [02](../experiments/02-synthetic-baseline.md), [03](../experiments/03-matched-render-pilot.md), [05](../experiments/05-mpfb-heads.md), [06](../experiments/06-eye-geometry.md)에 있다.
