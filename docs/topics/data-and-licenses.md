# 데이터와 가중치, 라이선스, 운영자 결정

"약관 없이 받을 수 있다", "상업적 사용이 허용된다", "라벨이 타깃 기반 실측이다"를 모두 만족하는 실제 눈 영상 데이터는 찾지 못했다. 그래서 이 프로젝트의 모든 실험 수치는 라이선스가 없거나 비상업인 자산에 의존하고, 연구용 결과로만 읽어야 한다.

이 페이지는 [report.md](../../report.md)의 질문 1 답, 결정 기록, 자산별 표를 묶어 다시 정리한다. 라이선스 원문 링크와 인용문은 [report.md 자산별 표](../../report.md#자산별-표)와 Phase 0 보고서에 있다.

## 실험에 실제로 쓴 자산

| 자산 | 역할 | 라이선스 | 상업적 사용 | 의존하는 실험 |
| --- | --- | --- | --- | --- |
| VRGaze | 1차 측정 기기. 타깃 기반 라벨 | 없음 | 불명확 | [01](../experiments/01-supervised-baseline.md), [02](../experiments/02-synthetic-baseline.md), [03](../experiments/03-matched-render-pilot.md), [05](../experiments/05-mpfb-heads.md), [06](../experiments/06-eye-geometry.md), [07](../experiments/07-teacher-adaptation.md), [08](../experiments/08-student-distillation.md), [09](../experiments/09-device-transfer.md), [10](../experiments/10-label-scale.md), [11](../experiments/11-appearance-gap.md) |
| RIT-Eyes S-General | 공개 합성 세트 | 없음 | 불명확 | [02](../experiments/02-synthetic-baseline.md), [04](../experiments/04-head-count.md), [07](../experiments/07-teacher-adaptation.md)의 시작 전 비교, [10](../experiments/10-label-scale.md)의 출력 폭 표 중 S-General 행 |
| Nymeria | 2차 기기(Aria Gen 1). 라벨은 Meta 모델 출력 | CC BY-NC 4.0 | 아니오 | [09](../experiments/09-device-transfer.md), [10](../experiments/10-label-scale.md) |
| Swirski eyemodel 렌더러 | 머리 1개 렌더 | MIT, 머리 모델 CC0 | 예 | [03](../experiments/03-matched-render-pilot.md), [06](../experiments/06-eye-geometry.md), [07](../experiments/07-teacher-adaptation.md), [08](../experiments/08-student-distillation.md), [11](../experiments/11-appearance-gap.md)의 진단 중 파일럿 행 |
| MPFB2와 MakeHuman 자산 | 여러 머리 렌더 | 코드 GPL-3.0(출력에 미치지 않는다), 자산 CC0 | 예 | [05](../experiments/05-mpfb-heads.md), [06](../experiments/06-eye-geometry.md), [11](../experiments/11-appearance-gap.md) |
| DINOv2 | teacher backbone | Apache 2.0 | 예 | [07](../experiments/07-teacher-adaptation.md), [08](../experiments/08-student-distillation.md) |
| Aria 공개 gaze 모델 | Aria 공개 라벨과의 관계 확인 | Apache 2.0 | 예 | [aria-sample](../../reports/phase1/aria-sample.md) |

- VRGaze와 RIT-Eyes에 의존하는 결과는 모두 "라이선스 불명확 자산에 의존"으로 표시한다. VRGaze는 Hugging Face에 공개돼 있지만 권리를 주는 문서가 없고, 참가자 동의서에는 회사가 모든 권리를 갖는다고 적혀 있다([Phase 0 vrgaze](../../reports/phase0/vrgaze.md)).
- MPFB의 형상 파일(`.target.gz`)에는 파일별 CC0 표기가 없다. 저장소의 `LICENSE.md`가 이 파일들을 CC0로 명시한다([mpfb-heads](../../reports/phase2/mpfb-heads.md)).
- Phase 5에서 처음부터 학습한 조건은 VRGaze에만 의존한다. 미세조정과 적응 조건은 Nymeria와 VRGaze 모두에 의존한다([report.md Phase 5](../../report.md#phase-5-결과-기기-간-전이)).
- 후속 시험 [10](../experiments/10-label-scale.md)에서 VRGaze 프레임이나 라벨의 모든 수치는 VRGaze에, Nymeria 수치는 Nymeria에도 의존한다. [11](../experiments/11-appearance-gap.md)은 VRGaze에 의존하고 RIT-Eyes와 Nymeria에는 의존하지 않는다([label-scale](../../reports/followup/label-scale.md), [appearance-gap](../../reports/followup/appearance-gap.md)).

## 공개 자산의 접근과 라이선스

[report.md 자산별 표](../../report.md#자산별-표)를 줄인 것이다. 상업, 재배포, 모델 배포 칸은 각각 상업적 사용, 데이터 재배포, 그 자산으로 학습한 모델의 배포를 뜻한다. "(추론)"은 문서에서 직접 읽지 못하고 다른 사실에서 끌어낸 값이다.

| 자산 | 지금 받을 수 있는가 | 상업 / 재배포 / 모델 배포 | 상세 |
| --- | --- | --- | --- |
| Aria 공개 gaze 모델 | 예. 공개 GitHub | 예 / 예 / 예 (Apache 2.0) | [aria-et-model](../../reports/phase0/aria-et-model.md) |
| DINOv2 | 예. 절차 없음 | 예 / 예 / 예 (Apache 2.0) | [backbones](../../reports/phase0/backbones.md) |
| DINOv3 | 약관 동의 후 | 조건부 예 / 같은 라이선스로만 / 증류 student는 불명확 | [backbones](../../reports/phase0/backbones.md) |
| GazeShift 코드와 체크포인트 | 예 | 불명확 / 불명확 / 불명확. 라이선스 파일 없음 | [vrgaze](../../reports/phase0/vrgaze.md) |
| DistillGaze | 아니오. 코드, 가중치, 데이터 미공개 | 해당 없음 | [backbones](../../reports/phase0/backbones.md) |
| VRGaze | 예. 공개 Hugging Face, 83.15 GB, 68명 | 불명확 / 아니오(추론) / 불명확 | [vrgaze](../../reports/phase0/vrgaze.md) |
| Aria ET 학습 데이터 (2,100명 이상, 611만 프레임) | 아니오. Meta 내부 데이터 | 해당 없음 | [aria-et-model](../../reports/phase0/aria-et-model.md) |
| Nymeria | 약관 동의 후. 이메일 제출, 약 70 TB, 264명 | 아니오 / 비상업으로 예 / 불명확 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| Aria Everyday Activities (AEA) | 약관 동의 후. 착용자 ID 없음 | 아니오 / 아니오 / 아니오 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| Aria Gen 2 Pilot | 약관 동의 후. 4명 | 아니오 / 비상업으로 예 / 불명확 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| Aria Digital Twin (ADT) | 약관 동의 후. 약 3.5 TB | 아니오 / 아니오 / 아니오 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| Reading in the Wild, Seattle | 약관 동의 후. 80명 | 아니오 / 비상업으로 예 / 불명확 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| Ego-Exo4D (Aria 부분) | 신청서 서명 후 | 불명확 / 아니오 / 예 | [aria-datasets](../../reports/phase0/aria-datasets.md) |
| TEyeD | 아니오. 논문의 두 호스트가 응답하지 않는다 | 아니오 / 아니오 / 불명확 | [teyed](../../reports/phase0/teyed.md) |
| NVGaze real, NVGaze synthetic | 약관 동의 후. Google Form | 아니오 / 아니오 / 불명확 | [nvgaze](../../reports/phase0/nvgaze.md) |
| OpenEDS 2019, OpenEDS2020 | 아니오 또는 미확인 | 아니오 / 아니오 / 불명확 | [openeds](../../reports/phase0/openeds.md) |
| RIT-Eyes 사전 렌더링 세트 | 예. zip 4개 77.6 GB, 풀면 604 GB | 불명확 / 불명확 / 불명확 | [synthetic-sources](../../reports/phase0/synthetic-sources.md) |
| Swirski eyemodel 렌더러 | 예. 공개 GitHub | 예 / 예 / 예 (MIT, 머리 CC0) | [synthetic-sources](../../reports/phase0/synthetic-sources.md) |
| RIT-Eyes 렌더러 | 아니오. 공식 코드와 장면, 머리 모델 비공개 | 배포된 상태로는 아니오 | [synthetic-sources](../../reports/phase0/synthetic-sources.md) |
| OpenSFEDS | 저자에게 이메일로 요청 | 예 / GPL로 예 / 불명확 | [synthetic-sources](../../reports/phase0/synthetic-sources.md) |
| UnityEyes | 예. zip 직접 다운로드 | 불명확 / 불명확 / 불명확 | [synthetic-sources](../../reports/phase0/synthetic-sources.md), [eye-assets](../../reports/phase2/eye-assets.md) |

머리와 눈 자산은 [머리와 눈 자산 조사](asset-survey.md)에 따로 있다.

## Aria 라벨이 무엇인가

- 모든 Aria 공개 데이터의 gaze는 Meta 모델의 출력이다. Gen 1은 MPS, Gen 2는 기기 내장 추적기다. 타깃 기반 실측은 없다([report.md](../../report.md#researchmd-33절-미확인-항목의-확인-결과)).
- 예전 MPS 모델의 일반 gaze는 공개 Aria 모델의 출력 그대로다. 공개 체크포인트가 샘플 녹화 123프레임의 라벨을 중앙값 0.000023° 차이로 재현한다. 입력을 `x / 255 - 0.5`로 넣어야 일치한다. AEA와 ADT의 라벨이 여기에 해당한다.
- Nymeria는 해당하지 않는다. 공개 모델과 약 2° 다르다. 개인 보정 gaze와 일반 gaze는 중앙값 1.93° 다르다. Aria 라벨 기준 오차를 이 수준 아래로 읽기는 어렵다([report.md](../../report.md#aria-공개-모델과-공개-라벨의-관계), [aria-sample](../../reports/phase1/aria-sample.md)).

## 운영자의 결정

출처는 [report.md 결정 기록](../../report.md#결정-기록)이다.

2026-12-02, Phase 0 보고 뒤에 운영자가 권고를 모두 승인했다.

- VRGaze를 1차 측정 기기로 삼는다. Aria는 운영자가 Nymeria 약관에 직접 동의한 뒤에 2차 기기로 붙인다. 운영자는 같은 날 Nymeria 약관(CC BY-NC 4.0)에 동의했다.
- 기본 teacher는 DINOv2다. DINOv3는 운영자가 라이선스에 동의한 뒤에 비교 실험으로 추가한다. Phase 3은 DINOv3를 돌리지 않았다([teacher-adaptation](../../reports/phase3/teacher-adaptation.md)의 Open questions).
- VRGaze와 RIT-Eyes 세트를 연구용으로 쓴다. 이 자산에 의존하는 결과는 모두 따로 표시한다.
- NVGaze, OpenSFEDS, TEyeD, OpenEDS에는 양식이나 이메일을 보내지 않는다.

2026-12-03, Phase 3 결과를 보고 운영자가 정했다.

- 사용자별 짧은 보정을 받아들일지는 지금 정하지 않는다. Phase 4는 보정 없는 수치와 9프레임 보정 수치를 따로 보고한다.
- 다음 작업은 MPFB2 머리 여러 개 렌더 시험 하나다([05](../experiments/05-mpfb-heads.md)). Phase 4와 Phase 5는 그 결과를 본 뒤에 시작한다.
- 끝난 세부 작업은 검증한 뒤에 작업별로 커밋한다.

Phase 5가 끝난 뒤에 운영자가 후속 시험 두 개를 골랐다. VRGaze 라벨의 크기([10](../experiments/10-label-scale.md))와 렌더와 실제 영상의 생김새 차이([11](../experiments/11-appearance-gap.md))다([report.md 후속 시험](../../report.md#후속-시험)).

작업자는 약관에 동의하지 않고, 계정을 만들지 않고, 양식이나 이메일을 보내지 않는다는 규칙을 따른다([shared-rules](../../reports/shared-rules.md)). 약관이 필요한 자산은 운영자가 직접 결정했다.

## 확인한 방법

- Phase 0 슬라이스 보고서 8개가 모두 `python3 scripts/check_phase0.py reports/phase0/<slice>.md`를 통과한다. 이 스크립트는 인용문이 저장한 원문 사본에 그대로 있는지와 보고서의 URL이 응답하는지를 확인한다. 인용문은 모두 573개다([report.md 검증](../../report.md#검증)).
- 조정자는 Aria 모델 저장소의 라이선스 파일, VRGaze의 Hugging Face 목록, DINOv3와 DINOv2의 게이트 상태와 라이선스, RIT-Eyes zip의 응답과 크기, Swirski 저장소의 MIT 표기, TEyeD 호스트의 무응답 등을 직접 다시 확인했다. 나머지 값은 작업자가 가져왔다.
- Phase 0에서 찾아보지 않은 것. Nymeria 부분 다운로드의 실제 용량, NVGaze 양식 뒤의 폴더가 아직 열리는지, OpenEDS 요청 이메일 주소가 아직 동작하는지, Swirski 렌더러에 더할 수 있는 CC0 머리와 홍채 자산이다. 마지막 항목은 Phase 2의 [자산 조사](asset-survey.md)가 다뤘다.
- 원문 사본은 `reports/phase0/evidence/<slice>/`에 있다. 다시 확인하려면 `python3 scripts/check_phase0.py reports/phase0/*.md report.md`를 실행한다.
