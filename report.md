# Near-eye gaze 연구 보고서

상태: Phase 0부터 3까지 마쳤다 (2026-12-03). 2026-12-03에 운영자가 다음 작업으로 MPFB2 머리 여러 개 렌더 시험을 골랐고, 그 시험은 끝났다. 머리 수를 늘려도, 눈의 기하를 해부학 값에 맞춰도 나아지지 않았다. Phase 4와 Phase 5가 진행 중이다. 운영자의 결정에 따라 1차 측정 기기는 VRGaze다.

VRGaze와 RIT-Eyes에는 라이선스가 없다. Nymeria는 비상업(CC BY-NC 4.0)이다. 아래의 모든 실험 수치는 이 자산들에 의존하므로 연구용 결과로만 읽어야 한다.

## 세 질문에 대한 답

### 1. 공개 데이터 중 무엇을 받아 쓸 수 있고, 라이선스는 무엇을 허용하는가

답이 나왔다.

- 약관 절차 없이 받을 수 있고 상업적 사용도 허용되는 자산은 세 개다. DINOv2(Apache 2.0), Aria 공개 gaze 모델(Apache 2.0), Swirski eyemodel 렌더러(MIT, 머리 모델 CC0).
- 실제 눈 영상 데이터 중 약관 절차 없이 받을 수 있는 것은 VRGaze 하나다. 라이선스가 어디에도 없어서 상업적 사용은 불명확하다.
- Aria 계열 데이터는 모두 이메일 제출과 라이선스 동의가 필요하고, 모두 비상업이다. gaze 라벨은 모두 Meta 모델의 출력이다. 타깃 기반 실측은 없다.
- Meta 논문이 "오픈소스"라고 쓴 Aria 학습 데이터(2,100명 이상, 611만 프레임)는 외부에서 받을 수 없다.
- TEyeD와 OpenEDS는 지금 동작하는 공식 다운로드 경로가 없다. NVGaze는 서명 약관이 필요하고 상업적 사용을 금지한다.
- "약관 없이 받을 수 있다", "상업적 사용이 허용된다", "라벨이 타깃 기반 실측이다"를 모두 만족하는 실제 데이터는 찾지 못했다.

자산별 근거는 아래 [자산별 표](#자산별-표)에 있다.

### 2. 합성 데이터, 라벨 없는 실제 영상, foundation model 증류 레시피를 16GB 한 장으로 재현할 수 있는가

teacher 단계까지의 답이 나왔다. student 증류(Phase 4)는 하지 않았다.

- 16 GB 한 장으로 돌릴 수 있다. 가장 무거운 조건의 peak VRAM이 6.51 GiB이고, 한 seed가 40분 안에 끝난다. Phase 3 전체에 GPU 약 7.4시간을 썼다.
- 라벨을 전혀 쓰지 않는 조건에서는 레시피가 작동하지 않는다. 합성 라벨에 라벨 없는 실제 영상을 더한 조건 (c)가 합성 라벨만 쓴 조건 (b)보다 나쁘다. ViT-B 기준 14.07 ± 1.48° 대 12.24 ± 0.12°다. 브리프 6절의 첫 번째 성공 기준을 넘지 못했다.
- 피험자마다 라벨 있는 프레임 9장으로 보정하면 (c)가 (b)를 모든 seed에서 이긴다. ViT-B 기준 3.12 ± 0.44° 대 4.58 ± 0.29°다. 같은 backbone을 실제 라벨로 학습하면 보정 없이 2.56 ± 0.12°다. DistillGaze 논문의 수치도 모두 9프레임 보정 뒤의 값이다.
- 병목은 합성 데이터다. 머리 모델 하나짜리 렌더로 학습한 모델은 출력 폭이 실제 시선 범위의 절반에 못 미친다. 적응 방법은 출력이 눈을 따라가는 정도를 높이지만 출력 폭은 정하지 못한다.
- 공개된 합성 데이터만으로는 레시피의 출발점을 만들지 못한다. 합성 전용 모델은 VRGaze 테스트 피험자에서 프레임 중앙값 16.84 ± 0.34°이고, 영상을 보지 않고 정면만 찍으면 18.63°, 실제 라벨로 지도학습하면 2.84 ± 0.13°다. DistillGaze 논문의 합성 전용 수치는 3.48°(E50U50)인데, 그쪽은 대상 기기에 맞춰 998명분을 렌더링했다.
- 카메라 시점을 맞춘 렌더는 도움이 되지만 머리 모델 하나로는 부족하다. 검증 피험자에서 17.12°가 13.89°로 내려갔다.
- 16 GB는 지금까지 제약이 아니었다. ResNet-18 학습의 peak VRAM은 2.8~3.9 GiB다.

Phase 0에서 확인한 전제는 다음과 같다.

- DistillGaze는 코드, 가중치, 데이터를 공개하지 않았다. 레시피는 논문만 보고 다시 구현해야 한다.
- 논문의 teacher인 DINOv3는 사용하는 순간 Meta의 DINOv3 License에 동의한 것으로 본다. 동의 없이 쓸 수 있는 대안은 DINOv2다.
- 라벨이 있는 합성 데이터 중 약관 없이 받을 수 있는 것은 RIT-Eyes 사전 렌더링 세트뿐이다. 라이선스가 없고, Aria 카메라 배치와 맞는 세트가 없다.
- Aria 배치에 맞춰 직접 렌더링할 수 있는 깨끗한 렌더러는 Swirski eyemodel 하나다. 머리 모델이 하나뿐이라 피험자 다양성이 부족하다.

### 3. 한 기기에서 학습한 모델이 다른 카메라 구성으로 얼마나 옮겨가는가

아직 답이 없다. Phase 5 실험을 하지 않았다. 두 기기의 데이터는 준비됐다. VRGaze(VR 헤드셋, 눈 아래 off-axis 카메라, 400×400)와 Aria Gen 1(글래스, 눈당 320×240)이다. 운영자가 2026-12-02에 Nymeria 약관에 동의했고, 236명분의 캐시를 만들었다. TEyeD와 OpenEDS는 받을 수 없어서 전이 대상에서 빠진다.

## 결정이 필요한 사항

`research.md` 7절의 중단 조건에 걸린 항목이다. 어떤 약관에도 동의하지 않았고, 어떤 양식도 제출하지 않았고, 데이터셋 전체를 받지 않았다.

| # | 결정 | 배경 | 권고 |
| --- | --- | --- | --- |
| 1 | proxy 기기를 Aria로 유지할 것인가 | Aria 데이터는 약관 동의가 필요하고 비상업이며 라벨이 모델 출력이다. 7절의 "Aria 데이터를 받을 수 없거나 라벨 품질이 부족한 경우"에 해당한다. | VRGaze를 1차 측정 기기로 삼고, Aria(Nymeria)를 2차 기기로 둔다. 이유는 아래 권고안에 있다. |
| 2 | Nymeria의 CC BY-NC 4.0에 동의하고 일부를 받을 것인가 | projectaria.com에 이메일을 제출하면 동의로 간주한다. 전체는 약 70 TB다. 피험자를 골라 `recording_head` 그룹만 받을 수 있다. 부분 용량은 공개되어 있지 않다. | 동의한다면 본인이 직접 제출한다. 받기 전에 Dataset Explorer에서 부분 용량을 확인한다. |
| 3 | DINOv3 License에 동의할 것인가 | 상업적 사용은 조건부로 허용된다. 증류한 student가 파생물인지는 라이선스에 정의가 없다. | 기본 teacher는 DINOv2로 한다. DINOv3는 동의한 뒤에 비교 실험으로 추가한다. |
| 4 | 라이선스 없는 공개 데이터(VRGaze, RIT-Eyes 세트)를 연구용으로 쓸 것인가 | 둘 다 누구나 받을 수 있지만 권리 부여 문서가 없다. | 쓴다. 이 자산에 의존하는 결과는 2절 규칙대로 보고서에 따로 표시한다. 조직의 법무 기준이 더 엄격하면 알려 달라. |
| 5 | NVGaze, OpenSFEDS, TEyeD, OpenEDS를 얻기 위해 양식이나 이메일을 보낼 것인가 | 각각 서명 약관, 저자 이메일, 저자 이메일, Meta 이메일이 필요하다. | 보내지 않는다. 넷 다 상업적 사용이 막혀 있거나 이 프로젝트와 맞지 않는다. |

## 결정 기록

2026-12-02에 운영자가 위 표의 권고를 모두 승인했다.

- VRGaze를 1차 측정 기기로 삼는다. Aria는 운영자가 Nymeria 약관에 직접 동의한 뒤에 2차 기기로 붙인다.
- 기본 teacher는 DINOv2다. DINOv3는 운영자가 라이선스에 동의한 뒤에 비교 실험으로 추가한다.
- VRGaze와 RIT-Eyes 세트를 연구용으로 쓴다. 이 자산에 의존하는 결과는 모두 따로 표시한다.
- NVGaze, OpenSFEDS, TEyeD, OpenEDS에는 양식이나 이메일을 보내지 않는다.

2026-12-03에 운영자가 Phase 3 결과를 보고 다음을 정했다.

- 사용자별 짧은 보정을 받아들일지는 지금 정하지 않는다. Phase 4는 보정 없는 수치와 9프레임 보정 수치를 따로 보고한다.
- 다음 작업은 MPFB2 머리 여러 개 렌더 시험 하나다. Phase 4와 Phase 5는 그 결과를 본 뒤에 시작한다.
- 끝난 세부 작업은 검증한 뒤에 작업별로 커밋한다.

## 권고안

VRGaze를 1차 기기로 시작하고, Aria는 약관 결정이 나면 2차 기기로 붙인다.

- VRGaze는 지금 약관 없이 받을 수 있는 유일한 실제 데이터다. 83.15 GB라서 100 GB 기준 아래다.
- VRGaze의 라벨은 VR 화면의 타깃에서 나온다. Aria 라벨은 모두 모델 출력이라서, Aria만으로는 오차를 실제 시선 기준으로 잴 수 없다.
- VRGaze는 파일 경로에 피험자 ID와 세션 ID가 있다. 5절의 피험자 단위 분할을 그대로 할 수 있다. AEA는 착용자 ID가 없어서 분할할 수 없다.
- 질문 3에는 기기 두 개가 필요하다. VRGaze와 Aria(Nymeria)가 그 조합이 된다.
- 합성 데이터는 RIT-Eyes 사전 렌더링 세트(77.6 GB)로 시작한다. 압축을 풀면 604 GB라서 `/data` 여유 공간(약 520 GB)을 넘는다. zip에서 직접 읽거나 축소본을 만든다.

이 권고의 약점은 두 가지다. VRGaze는 글래스가 아니라 VR 헤드셋이다. 그리고 VRGaze와 RIT-Eyes 세트에 라이선스가 없어서, 이 경로의 결과는 모두 "라이선스 불명확 자산에 의존"으로 표시해야 한다.

## Phase 1 결과: 평가 체계와 기준선

### 데이터 캐시

세 캐시 모두 조정자가 직접 열어서 개수, 피험자 분할, 라벨 값, 좌우 부호를 확인했다. 두 피험자에 걸친 세션은 어느 캐시에도 없다.

| 캐시 | 내용 | 라벨 | 크기 | 상세 |
| --- | --- | --- | --- | --- |
| `data/cache/vrgaze/r200s2` | 양안 쌍 626,357개, 200×200, 68명. 공식 테스트 7명 | 타깃 기반 | 47 GB | [vrgaze](reports/phase1/vrgaze.md) |
| `data/cache/nymeria/240x320s12` | 양안 쌍 235,045개, 240×320, 236명 | 모델 출력. 232명은 개인 보정 gaze | 34 GB | [nymeria](reports/phase1/nymeria.md) |
| `data/cache/rit-eyes/s-general` | 단안 렌더 48,000장, 200×200, 합성 머리 24개 | 렌더링 실측 | 1.8 GB | [rit-eyes](reports/phase1/rit-eyes.md) |

- 모든 눈 이미지는 왼쪽 눈처럼 보이도록 저장한다. 오른쪽 눈은 좌우 반전돼 있고, 예측을 라벨과 비교하기 전에 되돌린다.
- gaze 좌표계는 하나로 통일했다. +x가 피험자의 왼쪽, +y가 위, +z가 정면이다. 정의는 `near_gaze/gaze.py`에 있고 데이터셋마다 변환 테스트가 있다.
- VRGaze의 yaw 부호에는 가정이 하나 남아 있다. 파일 이름의 `_L`이 실제 왼쪽 눈이라는 것이다. 합성 모델의 yaw 예측이 실제 라벨과 +0.86의 상관을 보여서 이 가정과 맞는다.
- VRGaze 라벨에는 지연이 있다. 타깃이 점프한 직후 8~20프레임은 `label_ok` 표시로 걸러냈다. 움직이는 타깃에서 눈이 약 5프레임 늦는 것은 고치지 않았다.

### 지도학습 기준선 (VRGaze)

실제 라벨이 있을 때의 상한 근사치다. ResNet-18 하나를 두 눈이 공유하고, 눈마다 예측한 뒤 평균한다. 학습 55명, 검증 6명, 테스트는 공식 7명이다. 캘리브레이션은 하지 않았다.

| 지표 (°), seed 3개 평균 ± 표준편차 | `label_ok` (58,295쌍) | 고정 응시 구간 (987쌍) |
| --- | --- | --- |
| 프레임 50 / 75 / 95 백분위 | 2.84 ± 0.13 / 3.84 ± 0.18 / 5.90 ± 0.39 | 2.67 ± 0.08 / 3.82 ± 0.14 / 5.76 ± 0.64 |
| E50U50 / E75U75 / E90U90 | 2.56 ± 0.23 / 4.16 ± 0.27 / 6.13 ± 0.69 | 2.34 ± 0.24 / 3.71 ± 0.29 / 5.47 ± 0.59 |

- 파라미터 11,171,779개, 20 에폭, 배치 128쌍, peak VRAM 2.79 GiB. 학습 시간은 GPU를 혼자 쓴 seed 0이 72분이다. seed 1과 2는 GPU를 나눠 써서 118분과 171분이 걸렸다.
- E와 U 지표는 DistillGaze 정의를 따른다(arXiv 2604.02509, 4.3절). 테스트 피험자가 7명뿐이라 U75와 U90은 한두 사람의 값에 좌우된다.
- 한계는 사람별 고정 오프셋이다. 피험자별 오프셋을 빼면 프레임 중앙값이 2.84°에서 1.59 ± 0.01°로 내려간다. 이 값은 진단용이고 캘리브레이션 결과가 아니다. 오프셋을 채점하는 프레임에서 맞췄기 때문이다. 모델 출력은 실제 시선의 94~96%를 따라가고 상관은 0.99다.
- 학습을 길게 해도 나아지지 않는다. 검증 오차는 3 에폭 이후 멈췄고 학습 손실만 계속 줄었다.
- 두 눈 평균의 효과가 크다. 한쪽 눈만 쓰면 4.39°와 5.13°다.
- 재실행: `uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed 0`, 요약은 `uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised`. 상세는 [train-eval](reports/phase1/train-eval.md).

### Aria 공개 모델과 공개 라벨의 관계

- 예전 MPS 모델의 일반 gaze는 공개 Aria 모델의 출력 그대로다. 공개 체크포인트가 샘플 녹화 123프레임의 라벨을 중앙값 0.000023° 차이로 재현한다. 입력을 `x / 255 - 0.5`로 넣어야 일치한다. AEA와 ADT의 라벨이 여기에 해당한다.
- Nymeria는 해당하지 않는다. 일반 gaze 파일 236개가 모두 새 형식이고, 공개 모델과 약 2° 다르다. 개인 보정 gaze와 일반 gaze는 중앙값 1.93° 다르다. Aria 라벨 기준 오차를 이 수준 아래로 읽기는 어렵다.
- 상세는 [aria-sample](reports/phase1/aria-sample.md).

## Phase 2 결과: 합성 데이터

실제 라벨은 학습에도 에폭 선택에도 쓰지 않았다. 에폭은 학습에서 뺀 합성 프레임으로 골랐다. 실제 라벨이 학습이나 선택에 닿으면 실패하는 테스트가 있다.

| 학습 데이터 | 평가 대상 | 프레임 중앙값 (°) | seed | peak VRAM | 학습 시간 |
| --- | --- | --- | --- | --- | --- |
| 실제 라벨, 지도학습 | 테스트 7명 | 2.84 ± 0.13 | 3 | 2.79 GiB | 72분 |
| S-General 40,000장 | 테스트 7명 | 16.84 ± 0.34 | 3 | 3.85 GiB | 10분 |
| 영상 없이 정면만 찍기 | 테스트 7명 | 18.63 | 해당 없음 | 해당 없음 | 해당 없음 |
| S-General 40,000장 | 검증 6명 | 17.12 ± 0.55 | 3 | 3.85 GiB | 10분 |
| Swirski 렌더 3,200장, VRGaze 카메라 추정치 | 검증 6명 | 13.89 ± 0.25 | 3 | 1.48~2.04 GiB | 13~17분, GPU 공유 |

- 합성 전용 모델은 덜 학습된 것이 아니다. 학습에서 뺀 합성 머리 4개에서는 3.9~4.1°다. 합성과 실제 사이의 격차다.
- 오프셋 문제가 아니다. 피험자별 오프셋을 빼도 15.17°가 남는다. S-General 모델의 출력은 실제 yaw의 27%만 따라가고 pitch는 따라가지 않는다.
- S-General 안에서 조건을 바꿔도 달라지지 않았다. 카메라가 아래에 있는 프레임만 쓰기, 안경 프레임 빼기, 증강 없애기, 증강 강하게 하기 모두 seed 편차 안에 있다.
- 카메라를 맞추면 pitch 신호가 생긴다. 상관이 0.11에서 0.71로 오른다. 하지만 출력 폭이 실제 범위의 yaw 36%, pitch 23%에 그친다. 프레임을 800장에서 3,200장으로 늘려도 같다.
- VRGaze는 카메라 수치를 공개하지 않아서 영상에서 추정했다. 추정에는 gaze 라벨을 쓰지 않았다. 학습 피험자의 라벨은 추정 결과의 사후 점검과, 채택하지 않은 대안 실험 두 개에만 썼다.
- 결론. 공개 합성 세트는 Phase 3의 출발점이 못 된다. 머리 하나짜리 렌더를 더 키우는 것도 답이 아니다. 합성 경로를 제대로 가려면 사람 비율에 맞는 머리와 눈 모델이 여러 개 필요하고, 자산 탐색과 라이선스 선택이 선행돼야 한다.
- 상세는 [synthetic-baseline](reports/phase2/synthetic-baseline.md), [matched-render-pilot](reports/phase2/matched-render-pilot.md).

### 합성 머리 수의 영향

합성 머리 하나만 쓸 때의 비용을 쟀다. S-General에서 학습 머리 수를 바꿔 가며 같은 4개 머리(7, 12, 15, 18)에서 평가했다. 모든 실행은 9,360 스텝으로 같고, 마지막 에폭의 모델을 썼다. 이 측정은 처음 보는 합성 머리에 대한 것이고 실제 눈에 대한 것이 아니다.

| 학습 머리 수 | seed | 프레임 중앙값 (°) | 머리별 오프셋 제거 후 중앙값 (°) |
| ---: | ---: | ---: | ---: |
| 1 | 5 | 6.24 ± 1.28 | 5.16 |
| 2 | 3 | 4.81 ± 0.95 | 3.32 |
| 5 | 3 | 4.71 ± 0.20 | 2.58 |
| 10 | 3 | 4.23 ± 0.09 | 2.12 |
| 20 | 3 | 4.20 ± 0.04 | 1.97 |
| 대조: 머리 16개, 이미지 2,000장 | 3 | 3.77 ± 0.05 | 3.20 |

- 머리 하나는 중앙값 오차를 약 2° 올린다. 어떤 머리를 뽑느냐에 따라 4.82°에서 7.74°까지 흔들린다. seed마다 다른 머리를 뽑았다.
- 비용의 대부분은 이미지 수가 아니라 머리 수에서 온다. 같은 2,000장을 머리 16개에 나누면 오프셋 제거 후 격차의 61%가 메워진다.
- 캘리브레이션으로 메워지는 비용이 아니다. 머리별 오프셋을 빼도 머리 1개는 5.16°, 20개는 1.97°다. 오프셋 제거 열은 진단용이다.
- 대조 실행의 원래 중앙값(3.77°)이 머리 20개(4.20°)보다 낮은 이유는 확인하지 않았다.
- VRGaze에서의 격차 16.8°는 이 비용보다 훨씬 크다. 카메라 시점을 맞추는 일이 먼저다.
- 프레임 중앙값 열은 조정자가 실행 파일에서 다시 계산했다. 평가한 4개 머리가 어느 실행의 학습에도 들어가지 않았다는 것도 확인했다. 상세는 [head-count](reports/phase2/head-count.md).

### 머리와 눈 자산 조사

머리 여러 개로 렌더링하는 데 쓸 수 있는 자산을 조사했다. 머리 자산 15개와 눈 자산 17개다. 어떤 약관에도 동의하지 않았고, 아무것도 구매하지 않았고, 렌더링도 하지 않았다.

| 자산 | 지금 받을 수 있는가 | 정체성 | 상업적 사용 / 학습 모델 배포 | 약점 |
| --- | --- | --- | --- | --- |
| MPFB2 (MakeHuman) | 예 | 파라미터 생성. CC0 피부 36종 | 예 / 예. 자산은 CC0이고, 코드의 GPL은 출력에 미치지 않는다 | 눈 주변 피부가 mm당 약 2.6 텍셀이다. 눈꺼풀이 시선을 따라가지 않는다 |
| ICT-FaceKit | 예 | 통계 모델, 정체성 모드 100개 | 예 / 예 (MIT) | 피부 텍스처가 없다 |
| FLAME 2023 Open | 약관 동의 후. MPI 계정 가입 | 통계 모델, 형상 성분 300개 | 예 / 예 (CC BY 4.0) | 텍스처 공간은 비상업이다 |
| 3D Scan Store | 구매. 48개 묶음에 R&D 라이선스 포함 약 1,260파운드 | 묶음당 6~48개 | 사내 R&D는 예 / 불명확 | 렌더로 만든 데이터셋의 배포를 금지한다 |
| UnityEyes 2 | 예 | 스캔한 눈 주변 피부 20종 | 불명확 / 불명확 | 코드는 MIT다. 피부 텍스처는 구매한 스캔에서 나온 것으로 보인다(추론) |

- 약관 없이 받을 수 있고 상업적으로 깨끗한 여러 명분의 자산은 MPFB2와 ICT-FaceKit뿐이다. 머리와 눈을 모두 CC0로 주는 것은 MPFB2 하나다.
- SynthesEyes, NVGaze, RIT-Eyes는 모두 3D Scan Store의 유료 스캔을 썼다.
- Reallusion과 MetaHuman은 AI 학습 용도를 막는다. BFM, FaceScape, Headspace, UHM은 비상업이다.
- 상업적으로 쓸 수 있는 근적외선 홍채 텍스처는 찾지 못했다. CASIA, ND-IRIS-0405, PolyU는 연구용 한정이고 신청이 필요하다.
- 850~940 nm에서는 홍채 색 차이가 거의 사라지고 구조가 남는다. 피부 밝기 차이도 줄어든다. NIST의 100명 스펙트럼에서 가장 밝은 피부와 가장 어두운 피부의 비가 550 nm에서 3.66배, 850 nm에서 1.36배다.
- Meta의 근적외선 눈 스캔(195명)과 GazePrior의 데이터는 공개되지 않았다.
- 조정자가 확인한 것. 두 보고서가 `python3 scripts/check_phase0.py`를 통과한다. 인용문은 174개다. MPFB2, ICT-FaceKit, UnityEyes 2의 라이선스 문구는 원본에서 직접 받아 대조했다. 나머지 값은 작업자가 가져온 것이다.
- 상세는 [head-models](reports/phase2/head-models.md), [eye-assets](reports/phase2/eye-assets.md).

### MPFB2 머리 여러 개 렌더 시험

MPFB2의 CC0 자산으로 머리 여러 개를 만들어 파일럿과 같은 VRGaze 카메라 추정치로 렌더링했다. 학습은 파일럿과 같은 ResNet-18과 일정이다. 평가는 검증 피험자 6명, `label_ok`, seed 3개다. 테스트 피험자는 쓰지 않았다. 실제 라벨은 학습에도 에폭 선택에도 쓰지 않았다.

| 학습 렌더 | 프레임 중앙값 (°) | yaw 출력 폭 | pitch 출력 폭 | pitch 상관 | pitch 오프셋 (°) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 파일럿: Swirski 머리 1개, 3,200장 | 13.89 ± 0.25 | 0.36 | 0.23 | 0.71 | -6.49 |
| MPFB 머리 16개, 3,200장 | 14.33 ± 0.61 | 0.37 | 0.08 | 0.40 | -0.54 |
| MPFB 머리 16개, 16,000장 | 13.53 ± 0.15 | 0.37 | 0.17 | 0.67 | +1.98 |
| MPFB 머리 64개, 3,200장 | 13.98 ± 0.56 | 0.39 | 0.06 | 0.29 | +1.71 |
| 영상 없이 정면만 찍기 | 18.56 | | | | |

출력 폭은 실제 시선이 1° 움직일 때 예측이 움직이는 각도다. 학습에 쓴 머리 수는 에폭 선택용 머리를 뺀 값이다.

- 머리 수를 늘려도 나아지지 않는다. 실행 전에 적어 둔 규칙으로는 "도움이 안 된다"는 판정이다.
- 머리 여러 개는 오프셋을 없앤다. pitch 오프셋이 -6.49°에서 -0.54°로 줄고, 피험자별 오프셋 RMS가 5.3°에서 2.7°로 준다. 남는 오차는 좁은 출력 폭에서 온다.
- yaw 출력 폭은 모든 조건에서 0.36~0.42다. 렌더러 두 종, 머리 1~80개, 3,200~16,000장, 밝기 맞춤, 눈꺼풀 방식을 바꿔도 같다. 출력을 누르는 원인은 지금까지 만든 모든 렌더가 공유한다.
- 머리가 16개를 넘으면 머리보다 프레임 수가 효과가 있다. 16,000장은 3,200장보다 0.80° 낮고, 머리 64개는 0.35° 낮다.
- 렌더된 눈은 라벨 1°당 동공이 실제 눈보다 yaw 1.4배, pitch 1.7배 멀리 움직인다. 두 렌더러가 같다. 이 차이가 출력 폭을 누르는 원인인지는 아래 [렌더된 눈의 기하](#렌더된-눈의-기하)에서 시험했고, 원인이 아니었다.
- 라벨 점검. 모든 캐시의 모든 프레임에서 Blender의 눈 자세가 라벨과 0.01° 안에서 일치한다. 4,000장 중 3,862장에서 렌더된 동공이 라벨의 투영 위치에서 중앙값 7.5 px 안에 있다.
- 조정자가 확인한 것. 표의 프레임 중앙값을 실행 파일 15개에서 다시 계산했고 모두 일치한다. 평가 피험자가 검증 6명임을 확인했다. 렌더와 실제 프레임을 나란히 놓은 [비교 이미지](reports/phase2/mpfb-heads-gate.jpg)를 직접 봤다. 렌더는 대비가 강하고 눈이 프레임 안에서 작게 잡힌다. 출력 폭과 상관은 작업자의 측정이고 다시 재지 않았다.
- 미해결. MPFB의 형상 파일(`.target.gz`)에는 파일별 CC0 표기가 없다. 저장소의 `LICENSE.md`가 이 파일들을 CC0로 명시한다.
- 상세는 [mpfb-heads](reports/phase2/mpfb-heads.md).

### 렌더된 눈의 기하

렌더된 눈의 기하가 출력 폭을 누르는지 시험했다. 두 렌더러의 눈을 Blender 장면에서 mm 단위로 읽어 해부학 문헌(Ohlendorf 외 2022의 회전 중심, Aguirre 2019의 홍채)과 비교하고, MPFB 눈을 해부학 값에 맞춰 머리 16개, 16,000장 세트를 다시 렌더링했다. 평가 조건은 위와 같다.

| 학습 렌더 | 프레임 중앙값 (°) | yaw 출력 폭 | pitch 출력 폭 | yaw 상관 | pitch 상관 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 교정 전: MPFB 머리 16개, 16,000장 | 13.53 ± 0.15 | 0.37 | 0.17 | 0.85 | 0.67 |
| 해부학 값에 맞춘 눈, 같은 머리와 프레임 | 13.71 ± 0.46 | 0.35 | 0.15 | 0.83 | 0.61 |

- 눈의 기하는 원인이 아니다. 실행 전에 적어 둔 규칙으로 "원인이 아니다"는 판정이다.
- 조정자의 가설은 일부만 맞았다. Swirski 눈은 해부학 값에서 벗어난다. 동공이 홍채 폭 대비 yaw 1.35배, pitch 1.75배 멀리 움직인다. MPFB 눈은 yaw가 해부학 값의 1.04배로 맞고, pitch만 1.34배로 벗어난다. 회전 중심을 하나만 쓰기 때문이다.
- 해부학 값에서 벗어나는 쪽은 오히려 실제 프레임이다. VRGaze의 동공은 라벨 1°당 해부학적 눈의 0.74~0.85배만 움직인다. 원인 후보는 두 가지다. VRGaze 라벨이 눈의 회전을 크게 적고 있거나, 피험자들의 회전 중심이 문헌 표본보다 동공에 가깝다. 어느 쪽인지는 가리지 못했다.
- 교정은 렌더에는 먹혔고 모델에는 먹히지 않았다. 렌더된 동공의 pitch 이동량은 교정 전의 0.76배로 줄었지만 모델의 pitch 출력 폭은 그대로다.
- 기하로 설명되는 압축은 0.74~0.85배까지다. 측정된 출력 폭 0.35~0.37이 되려면 약 0.45배의 요인이 더 필요하고, 기하를 바꾼 어떤 시도도 이 요인을 건드리지 못했다. 남은 후보는 렌더와 실제 영상의 생김새 차이다(추론).
- 조정자가 확인한 것. 두 행의 프레임 중앙값을 실행 파일에서 다시 계산했고 일치한다. [측정 이미지](reports/phase2/eye-geometry-limbus.jpg)를 직접 봤다. 실제 프레임에는 조명 반사점이 고리 모양으로 8~10개 보이고 홍채와 흰자의 대비가 약하다. 렌더에는 반사점 고리가 없고 홍채 무늬, 속눈썹, 흰자의 대비가 강하다. 해부학 수치와 요인 분해는 작업자의 측정이고 다시 재지 않았다.
- 상세는 [eye-geometry](reports/phase2/eye-geometry.md).

## Phase 3 결과: teacher 적응

DistillGaze의 teacher 적응을 16 GB 한 장에서 다시 구현했다. backbone은 DINOv2 ViT-S/14와 ViT-B/14다. 합성 라벨은 VRGaze 카메라 추정치로 렌더링한 Swirski 파일럿 세트(머리 1개, 4,000장)에서 온다. 라벨 없는 실제 영상은 VRGaze 학습 피험자 55명의 507,636쌍이다. 모든 조건은 3,000 스텝이고, 라벨 없는 조건은 마지막 스텝의 모델을 쓴다.

실제 라벨은 라벨 없는 조건의 학습에도 모델 선택에도 닿지 않는다. 라벨만 다른 두 캐시로 학습해서 가중치가 같은지 보는 테스트가 있다.

### 테스트 피험자 7명, `label_ok`, 프레임 중앙값 (°), seed 3개

| 조건 | ViT-S, 보정 없음 | ViT-S, 9프레임 보정 | ViT-B, 보정 없음 | ViT-B, 9프레임 보정 |
| --- | ---: | ---: | ---: | ---: |
| (a) backbone 고정, 선형 층만 학습 | 14.83 | 14.21 | 13.75 | 12.49 |
| (b) 합성 라벨로 미세조정 | 13.61 ± 0.48 | 5.48 ± 0.44 | 12.24 ± 0.12 | 4.58 ± 0.29 |
| (c) 합성 라벨과 라벨 없는 실제 영상 | 15.41 ± 1.38 | 3.56 ± 0.77 | 14.07 ± 1.48 | 3.12 ± 0.44 |
| 참조: 실제 라벨로 미세조정 | 2.56 ± 0.12 | 1.53 ± 0.01 | 측정 안 함 | 측정 안 함 |

- (a)는 결정적이라 실행이 하나다. ViT-B의 실제 라벨 참조는 검증 피험자에서만 쟀고 seed 하나에 4.47°다. ViT-S는 같은 피험자에서 4.53 ± 0.01°다.
- 9프레임 보정은 피험자마다 라벨 있는 프레임 9장으로 yaw와 pitch의 affine 변환(숫자 6개)을 맞추고 나머지 프레임에서 채점한 값이다. 20번 뽑아 평균했다. 사용자별 캘리브레이션이므로 보정 없는 수치와 별개의 조건이다.
- 보정 조건은 작업자가 검증 피험자 결과를 본 뒤, 테스트 점수를 보기 전에 정의했다.

| 조건 | peak VRAM | seed당 학습 시간 | 스텝당 구성 |
| --- | ---: | ---: | --- |
| ViT-S (b) | 3.40 GiB | 11분 | 합성 128장, 2회 누적 |
| ViT-S (c) | 6.51 GiB | 14~28분, GPU 공유 | 합성 128장과 실제 128장, 2회 누적 |
| ViT-B (b) | 4.46 GiB | 15분 | 합성 128장, 4회 누적 |
| ViT-B (c) | 5.04 GiB | 39~40분 | 합성 128장과 실제 128장, 8회 누적 |

### 읽는 법

- 브리프 6절의 성공 기준은 넘지 못했다. 보정 없는 조건에서 (c)의 모든 seed가 (b)의 모든 seed와 같거나 높다. ViT-S와 ViT-B 모두 그렇다.
- 보정 조건에서는 반대다. (c)의 모든 seed가 (b)의 모든 seed보다 낮다. ViT-B는 가장 나쁜 (c)가 3.62°, 가장 좋은 (b)가 4.24°다.
- 오프셋만 보정하면 거의 나아지지 않는다. (b) 11.79°, (c) 13.58°다. 문제가 오프셋이 아니라 출력 폭이기 때문이다. ViT-B (b)의 출력은 실제 yaw의 45%, pitch의 32%만큼만 움직인다.
- (c)가 하는 일은 출력이 눈을 따라가는 정도를 높이는 것이다. ViT-B의 pitch 상관이 0.86에서 0.94로 오른다. 출력 폭은 오히려 조금 줄어서 보정 없는 오차가 나빠진다.
- 사전학습 backbone은 합성에서 실제로의 전이를 돕지 않았다. 검증 피험자에서 ViT-S (b)는 13.93°, 처음부터 학습한 ResNet-18은 13.89°다. 실제 라벨로는 ViT-S가 2.56 ± 0.12°, ResNet-18이 2.84 ± 0.13°다.
- 논문 방식의 눈별 pseudo-label도 낫지 않았다. ViT-S에서 보정 없이 16.04 ± 2.71°다.
- 논문과의 비교는 방향성 참고다. 논문의 모든 수치는 9프레임 보정 뒤의 값이다(arXiv 2604.02509, 4.3절). 논문에서는 (b)에 해당하는 조건이 E50U50 2.01°, (c)가 1.33°로 34% 낮다(같은 논문 Tab. 1). 여기서는 보정 조건의 프레임 중앙값이 ViT-B에서 4.58°에서 3.12°로 32% 낮다. 지표가 다르고 기기, 데이터, backbone도 달라서 절대값은 비교할 수 없다.

### 논문과 다른 점

- backbone이 DINOv3가 아니라 DINOv2다. 운영자가 DINOv3 라이선스에 동의하지 않았다.
- 합성 데이터가 머리 1개의 4,000장이다. 논문은 기기에 맞춘 998명분 165,000장이다.
- 라벨 없는 실제 영상이 55명이다. 논문은 1,825명이다.
- 학습이 128장씩 3,000 스텝이다. 논문은 256장씩 최대 50,000 스텝이다.
- 합성 세트가 단안이라 눈별 head를 쓴다. 논문은 양안 head다.
- 논문이 값을 밝히지 않은 loss 상수, projector 폭, 증강 일부는 직접 정했다. 전체 목록은 [teacher-adaptation](reports/phase3/teacher-adaptation.md)의 "Departures" 절에 있다.

### 조정자가 확인한 것

- 표의 보정 없는 수치를 저장된 예측과 캐시 라벨에서 직접 다시 계산했고, 모두 일치한다.
- 9프레임 보정을 별도 코드로 다시 구현했다. ViT-S (b) 5.63 ± 0.43°, (c) 3.68 ± 0.80°, ViT-B (b) 4.72 ± 0.27°, (c) 3.24 ± 0.51°가 나왔다. 작업자 수치와 0.15° 안에서 맞고, seed별 순서도 같다.
- 테스트에 쓴 설정 파일은 고정 시점의 해시와 일치한다. `near_gaze/teacher.py`는 마지막 실행 뒤에 docstring 한 줄이 바뀌었고 그 밖의 차이는 없다.
- 전체 테스트 94개가 통과한다.
- 출력 폭, 상관, 원인 해석은 작업자의 측정과 추론이고 조정자가 다시 재지 않았다.

### 다음 단계 후보

운영자가 2026-12-03에 첫 항목을 골랐다([결정 기록](#결정-기록)).

- 머리 여러 개로 렌더링하는 시험은 끝났고, 머리 수는 병목이 아니었다([MPFB2 머리 여러 개 렌더 시험](#mpfb2-머리-여러-개-렌더-시험)). 렌더된 눈의 기하도 원인이 아니었다([렌더된 눈의 기하](#렌더된-눈의-기하)). 남은 후보는 렌더와 실제 영상의 생김새 차이다.
- Phase 4에서 ViT-B (c)를 teacher로 쓸 때는 보정 없는 수치와 9프레임 보정 수치를 따로 보고한다.
- 라벨 없는 모델 선택 신호를 쓴다. 작업자 측정으로는 라벨 없는 실제 프레임에서 예측이 퍼진 정도가 테스트 오차와 r = -0.84로 움직인다(실행 15개).
- `evaluate`가 teacher 모델을 직접 읽도록 고친다. 지금은 `near_gaze/teacher.py`가 분해 코드를 복사해 쓴다.

## 자산별 표

표의 값은 각 슬라이스 보고서에서 가져왔다. 슬라이스 보고서의 모든 라이선스 인용문은 저장한 원문 사본과 대조했다([검증](#검증) 참고). "(추론)"은 문서에서 직접 읽지 못하고 다른 사실에서 끌어낸 값이다. 상업, 재배포, 모델 배포 칸은 각각 상업적 사용, 데이터 재배포, 그 자산으로 학습한 모델의 배포를 뜻한다.

### 모델과 가중치

| 자산 | 지금 받을 수 있는가 | 크기 | 상업 / 재배포 / 모델 배포 | 라이선스 원문 | 중단 조건 | 상세 |
| --- | --- | --- | --- | --- | --- | --- |
| Aria 공개 gaze 모델 | 예. 공개 GitHub, 절차 없음 | `weights.pth` 11.3 MB, 파라미터 1,402,182개 | 예 / 예 / 예 | [Apache 2.0](https://github.com/facebookresearch/projectaria_eyetracking/blob/main/LICENSE) | 없음 | [aria-et-model](reports/phase0/aria-et-model.md) |
| DINOv2 | 예. Meta CDN과 Hugging Face, 절차 없음 | ViT-S/14 88 MB, ViT-B/14 346 MB | 예 / 예 / 예 | [Apache 2.0](https://github.com/facebookresearch/dinov2/blob/main/LICENSE) | 없음 | [backbones](reports/phase0/backbones.md) |
| DINOv3 | 약관 동의 후. 공식 Hugging Face 저장소는 수동 승인제다. `timm/` 미러는 승인이 없지만 사용하면 라이선스에 동의한 것이 된다 | ViT-S/16 86 MB, ViT-B/16 343 MB | 조건부 예 / 같은 라이선스로만 / fine-tune은 같은 라이선스로, 증류 student는 불명확 | [DINOv3 License (Meta)](https://ai.meta.com/resources/models-and-libraries/dinov3-license/), [저장소 사본](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md) | 약관 | [backbones](reports/phase0/backbones.md) |
| GazeShift 코드와 체크포인트 | 예. 공개 GitHub와 Google Drive | 체크포인트 355 MB | 불명확 / 불명확 / 불명확. 라이선스 파일 없음 | 없음. [저장소](https://github.com/gazeshift3/gazeshift) | 없음 | [vrgaze](reports/phase0/vrgaze.md) |
| DistillGaze | 아니오. 코드, 가중치, 데이터 모두 미공개 | 해당 없음 | 해당 없음 | 없음. [논문](https://arxiv.org/abs/2604.02509) | 없음 | [backbones](reports/phase0/backbones.md) |

### 실제 눈 영상 데이터

| 자산 | 지금 받을 수 있는가 | 크기, 피험자 | gaze 라벨 | 상업 / 재배포 / 모델 배포 | 라이선스 원문 | 중단 조건 | 상세 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VRGaze | 예. 공개 Hugging Face, 절차 없음 | 83.15 GB, 68명. 피험자 ID와 세션 ID 있음 | 타깃 기반. VR 화면의 응시점 | 불명확 / 아니오(추론) / 불명확 | 없음. [데이터셋 페이지](https://huggingface.co/datasets/gazeshift/VRGaze) | 없음 | [vrgaze](reports/phase0/vrgaze.md) |
| Aria ET 학습 데이터 (2,100명 이상, 611만 프레임) | 아니오. Meta 내부 데이터 | 비공개 | 타깃 기반. 휴대폰 화면의 마커 | 해당 없음 | 없음 | 없음 | [aria-et-model](reports/phase0/aria-et-model.md) |
| Nymeria | 약관 동의 후. 이메일 제출 | 약 70 TB, 264명. 가명 ID와 세션 ID 있음 | 모델 출력. MPS general과 personalized, depth 포함 | 아니오 / 비상업으로 예 / 불명확 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt) | 약관, 용량 | [aria-datasets](reports/phase0/aria-datasets.md) |
| Aria Everyday Activities (AEA) | 약관 동의 후. 이메일 제출 | 약 353 GB. 착용자 수와 착용자 ID 없음 | 모델 출력. MPS general(구 모델), depth 없음 | 아니오 / 아니오 / 아니오 | [AEA License Agreement](https://www.projectaria.com/datasets/aea/license/) | 약관, 용량 | [aria-datasets](reports/phase0/aria-datasets.md) |
| Aria Gen 2 Pilot | 약관 동의 후. 이메일 제출 | 용량 미공개, 4명 | 모델 출력. Gen 2 기기 내장 추적기 | 아니오 / 비상업으로 예 / 불명확 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt) | 약관 | [aria-datasets](reports/phase0/aria-datasets.md) |
| Aria Digital Twin (ADT) | 약관 동의 후. 이메일 제출 | 약 3.5 TB. 착용자 ID 없음 | 모델 출력. MPS general(구 모델) | 아니오 / 아니오 / 아니오 | [ADT License Agreement](https://www.projectaria.com/datasets/adt/license/) | 약관, 용량 | [aria-datasets](reports/phase0/aria-datasets.md) |
| Reading in the Wild, Seattle | 약관 동의 후. 이메일 제출 | 용량 미공개, 80명. 참가자 ID 못 찾음 | 모델 출력. MPS general과 personalized | 아니오 / 비상업으로 예 / 불명확 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt) | 약관, 용량(추론) | [aria-datasets](reports/phase0/aria-datasets.md) |
| Ego-Exo4D (Aria 부분) | 신청서 서명 후. 승인에 약 48시간 | 눈 영상이 든 부분이 12.3 TB, 800명 이상 | 모델 출력. MPS | 불명확 / 아니오 / 예 | [Ego-Exo4D License (초안 표시)](https://ego4d-data.org/pdfs/Ego-Exo4D-Model-License.pdf) | 약관, 용량 | [aria-datasets](reports/phase0/aria-datasets.md) |
| projectaria_tools 샘플 녹화 | 예. 공개 GitHub | 75 MB, 눈 프레임 123장, 1명 | 모델 출력. MPS general(구 모델) | 불명확 / 불명확 / 불명확 | 없음. [샘플 파일](https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/mps_sample/sample.vrs) | 없음 | [aria-datasets](reports/phase0/aria-datasets.md) |
| TEyeD | 아니오. 논문의 두 호스트가 2026-12-02에 응답하지 않는다. 남은 경로는 저자 이메일 | 용량 미공개. 100 GB 초과(추론). 배포분은 약 1,440만 장 | 모델 출력. 홍채 타원에 맞춘 3D 안구 모델의 광축 | 아니오 / 아니오 / 불명확 | 없음. [논문](https://arxiv.org/abs/2102.02115) | 약관, 용량(추론) | [teyed](reports/phase0/teyed.md) |
| NVGaze real | 약관 동의 후. 이름, 소속, 이메일을 적는 Google Form | 용량 미공개. 100 GB 초과(추론). 35명(NVIDIA 페이지 기준) | 타깃 기반 | 아니오 / 아니오 / 불명확 | [Participant Agreement](https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform) | 약관 | [nvgaze](reports/phase0/nvgaze.md) |
| OpenEDS 2019 | 아니오. 대회 페이지가 사라졌다 | 용량 미공개, 152명 | 없음 | 아니오 / 아니오 / 불명확 | [대회 규칙 1](https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-1-FINAL.pdf), [대회 규칙 2](https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-2-FINAL.pdf) | 약관 | [openeds](reports/phase0/openeds.md) |
| OpenEDS2020 gaze prediction | 미확인. 2021년 공식 페이지는 요청 접수를 끝냈다고 적었다 | 용량 미공개, 80명. 라벨이 공개된 것은 40명, 약 19.8만 장 | 모델 출력. 타깃으로 보정한 추적기 | 아니오 / 아니오 / 불명확 | [대회 규칙](https://research.fb.com/wp-content/uploads/2020/04/Final_Rules_Gaze_Prediction.pdf) | 약관 | [openeds](reports/phase0/openeds.md) |
| OpenEDS2020 segmentation | 미확인. gaze track과 같은 경로 | 용량 미공개, 74명 | 없음 | 아니오 / 아니오 / 불명확 | [대회 규칙](https://research.fb.com/wp-content/uploads/2020/04/Final_Sparse_Semantic_Segmentation.pdf) | 약관 | [openeds](reports/phase0/openeds.md) |

### 합성 데이터와 렌더러

| 자산 | 지금 받을 수 있는가 | 크기, 피험자 | 상업 / 재배포 / 모델 배포 | 라이선스 원문 | 중단 조건 | 상세 |
| --- | --- | --- | --- | --- | --- | --- |
| RIT-Eyes 사전 렌더링 세트 (S-NVGaze, S-OpenEDS, S-General, S-Natural) | 예. HTTP 직접 다운로드, 절차 없음 | zip 4개로 77.6 GB, 풀면 604 GB. 합성 머리 24개 | 불명확 / 불명확 / 불명확 | 없음. [프로젝트 페이지](https://cs.rit.edu/~cgaplab/RIT-Eyes/) | 없음 | [synthetic-sources](reports/phase0/synthetic-sources.md) |
| Swirski eyemodel 렌더러 | 예. 공개 GitHub | 저장소 8 MB. 머리 1개, 홍채 텍스처 2개 | 예 / 예 / 예 | [MIT](https://github.com/LeszekSwirski/eyemodel), 머리 모델은 CC0 | 없음 | [synthetic-sources](reports/phase0/synthetic-sources.md) |
| RIT-Eyes 렌더러 | 아니오. 공식 코드가 없고 장면 파일과 머리 모델이 비공개다 | 머리 24개는 3D Scan Store에서 구매 | 배포된 상태로는 아니오 | 없음 | 약관 | [synthetic-sources](reports/phase0/synthetic-sources.md) |
| NVGaze synthetic | 약관 동의 후. NVGaze real과 같은 양식 | 약 2 TB(추론). 머리 10개 | 아니오 / 아니오 / 불명확 | [Participant Agreement](https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform) | 약관, 용량 | [nvgaze](reports/phase0/nvgaze.md) |
| OpenSFEDS | 저자에게 이메일로 요청. 예전 Dropbox 링크는 죽었다 | 70~140 GB(추론). 합성 정체성 60개 | 예 / GPL로 예 / 불명확 | [GPL-3.0](https://github.com/facebookresearch/OpenSFEDS/blob/main/LICENSE) | 약관 | [synthetic-sources](reports/phase0/synthetic-sources.md) |
| UnityEyes | 예. zip 직접 다운로드. 소스는 UnityEyes 2 저장소에 있다 | 229 MB. 절차적 생성 | 불명확 / 불명확 / 불명확. 코드는 MIT이고 피부 텍스처의 권리는 불명확하다 | zip에는 없음. 소스는 [MIT](https://github.com/alexanderdsmith/UnityEyes2/blob/main/LICENSE) | 없음 | [synthetic-sources](reports/phase0/synthetic-sources.md), [eye-assets](reports/phase2/eye-assets.md) |

## `research.md` 3.3절 [미확인] 항목의 확인 결과

| 항목 | 결과 |
| --- | --- |
| Aria gaze 라벨이 pseudo-GT인가 | 맞다. 모든 Aria 공개 데이터의 gaze는 Meta 모델 출력이다. Gen 1은 MPS, Gen 2는 기기 내장 추적기다. |
| Aria 학습 데이터 전체를 외부에서 받을 수 있는가 | 없다. 논문에 인용이나 URL이 없고, Aria 데이터셋 페이지, Hugging Face, GitHub에서 찾지 못했다. 찾아본 곳의 목록은 슬라이스 보고서에 있다. |
| Aria 공개 gaze 모델의 저장소 위치 | 추정이 맞다. `facebookresearch/projectaria_eyetracking`이다. |
| VRGaze 다운로드 가능 여부와 라이선스 | 받을 수 있다. 라이선스는 없다. |
| NVGaze 라이선스 | 연구용 한정이 맞고, 추정보다 엄격하다. 같은 조직 안에서의 공유도 금지한다. |
| OpenEDS 라이선스와 2020 버전 접근 | 추정보다 엄격하다. 대회 규칙이 데이터 사용을 대회 목적으로 한정한다. 2020 버전은 동작하는 공식 경로를 찾지 못했다. |
| DINOv2가 Apache 2.0인가 | 맞다. 코드와 가중치 모두 그렇다. 2023-08-31 이전에는 CC BY-NC 4.0이었다. |

## `research.md`에서 고칠 내용

- Aria 공개 gaze 모델은 표준 ResNet-18이 아니다. 파라미터 1,402,182개의 작은 bottleneck ResNet이다. 표준 ResNet-18은 약 1,170만 개다. Gen 1의 양안 결합 프레임만 입력으로 받는다.
- 모델 학습 규모는 Meta 문서 두 곳이 서로 다르다. Gen 1 문서는 "약 1,200명, 약 200만 프레임"이라고 적고, Meta 논문(Mansour et al., IEEE Access 2025)은 1,500명이라고 적는다.
- OpenEDS2020은 저자 표기로 on-axis다. `research.md`는 off-axis라고 적었다. OpenEDS 2019에는 gaze 라벨이 없다.
- TEyeD는 트래커 7종 중 5종만 배포했다. 배포분은 약 1,440만 장이다. gaze vector는 타깃 기반이 아니다.
- VRGaze 메타데이터의 이미지 수는 2,488,200장이다. 논문은 210만 장이라고 적었다. 차이의 원인은 확인하지 못했다.
- AEA는 착용자 ID가 없어서 피험자 단위로 나눌 수 없다. 라이선스가 허용하는 연구 분야 목록에 gaze 추정이 없다.
- NVGaze real의 피험자 수는 출처마다 다르다. NVIDIA 페이지는 35명, 논문 초안은 30명, VRGaze 논문은 49명이다.
- DistillGaze 수치(3.1절, 3.2절)는 논문과 일치한다.

## Phase 1로 넘기는 열린 문제

- Aria 공개 데이터의 `general_eye_gaze.csv`가 공개 gaze 모델의 출력과 같은지 확인한다. 같다면 그 라벨로 학습하는 것은 공개 모델을 복제하는 일이다. 샘플 녹화 한 개로 비교할 수 있다.
- VRGaze의 yaw와 pitch 부호 규약은 문서에 없다. 데이터로 추정한 값은 yaw 양수가 피험자의 오른쪽, pitch 양수가 위쪽이다. 더 많은 피험자로 확인하고 단위 테스트를 붙인다.
- RIT-Eyes의 부호는 측정값 기준으로 azimuth 양수가 이미지 오른쪽, elevation 양수가 위쪽이다. 코드 주석 한 곳이 이와 반대로 적혀 있다.
- Nymeria의 보정(calibration) 구간이 공개 VRS에 들어 있으면 피험자당 몇 초의 타깃 기반 라벨을 얻을 수 있다. 약관 동의 후에 한 시퀀스를 열어야 확인할 수 있다.

## 검증

- 슬라이스 보고서 8개가 모두 `python3 scripts/check_phase0.py reports/phase0/<slice>.md`를 통과한다. 이 스크립트는 인용문이 저장한 원문 사본에 그대로 있는지와 보고서의 URL이 응답하는지를 확인한다. 인용문은 모두 573개다. Wayback Machine 검색 URL 하나는 응답이 느려서 실행에 따라 시간 초과가 날 수 있다.
- 조정자가 직접 다시 확인한 항목은 다음과 같다. Aria 모델 저장소의 라이선스 파일, 가중치 크기와 해시, 파라미터 수. VRGaze의 Hugging Face 목록(게이트 없음, 83.15 GB, 라이선스 필드 없음). DINOv3와 DINOv2 저장소의 게이트 상태와 라이선스 필드. DINOv3 License의 재배포 조항. RIT-Eyes zip 4개의 응답과 크기. Swirski 저장소의 MIT 표기. TEyeD Tübingen 호스트의 무응답. Gen 1 문서의 "약 1,200명" 문장.
- 나머지 값은 작업자가 가져온 것이고 조정자가 다시 가져오지는 않았다. "(추론)" 표시가 없는 값은 작업자가 해당 페이지를 읽고 인용문을 남긴 값이다.
- 찾아보지 않은 것. Nymeria 부분 다운로드의 실제 용량. NVGaze 양식 제출 뒤에 나오는 폴더가 아직 열리는지. OpenEDS 요청 이메일 주소가 아직 동작하는지. Swirski 렌더러에 더할 수 있는 CC0 머리와 홍채 자산.

## 다시 실행하는 방법

	python3 scripts/check_phase0.py reports/phase0/*.md report.md

저장한 원문 사본은 `reports/phase0/evidence/<slice>/`에 있다. 저장소 클론과 샘플 파일은 `data/_phase0/<slice>/`에 있다.
