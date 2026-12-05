# 문서 목차

[report.md](../report.md)와 `reports/` 아래 작업자 보고서의 결과를 실험별, 주제별로 다시 묶었다. 수치는 모두 그 보고서들에서 가져왔고, 각 페이지가 출처를 링크한다. 이 문서와 report.md가 다르면 report.md를 따른다.

VRGaze와 RIT-Eyes에는 라이선스가 없고, Nymeria는 비상업(CC BY-NC 4.0)이다. 모든 실험 수치는 이 자산들에 의존하므로 연구용 결과로만 읽는다.

## 실험

읽는 순서대로 번호를 붙였다. 10과 11은 Phase 5가 끝난 뒤에 운영자가 고른 후속 시험이다.

- [01. 지도학습 기준선](experiments/01-supervised-baseline.md): 실제 VRGaze 라벨로 학습한 ResNet-18, 테스트 2.84 ± 0.13°.
- [02. 합성 전용 기준선](experiments/02-synthetic-baseline.md): RIT-Eyes S-General만으로 학습, 테스트 16.84 ± 0.34°.
- [03. 카메라를 맞춘 렌더 파일럿](experiments/03-matched-render-pilot.md): VRGaze 카메라로 렌더한 Swirski 머리 1개, 검증 13.89 ± 0.25°.
- [04. 합성 머리 수 곡선](experiments/04-head-count.md): 합성 머리 1~20개, 처음 보는 합성 머리에서의 비용.
- [05. MPFB2 머리 여러 개](experiments/05-mpfb-heads.md): CC0 머리 16~64개, 머리 수는 병목이 아니다.
- [06. 렌더된 눈의 기하](experiments/06-eye-geometry.md): 해부학 값에 맞춘 눈, 기하는 원인이 아니다.
- [07. Teacher 적응](experiments/07-teacher-adaptation.md): DINOv2로 DistillGaze teacher 재구현, 보정 없이는 (c)가 (b)보다 나쁘다.
- [08. Student 증류](experiments/08-student-distillation.md): 0.71M student가 라벨 없는 teacher를 보정 없이 1.6%, 보정 뒤 5% 안에서 따라간다.
- [09. 기기 간 전이](experiments/09-device-transfer.md): Aria Gen 1에서 VRGaze로, 라벨 피험자 수에 따른 오차 곡선.
- [10. VRGaze 라벨의 크기](experiments/10-label-scale.md): 라벨 1°는 눈의 회전 약 0.85°(yaw)와 0.83°(pitch)이고, 라벨은 탄젠트 격자 위에 있다. GPU 없음.
- [11. 렌더와 실제 영상의 생김새 차이](experiments/11-appearance-gap.md): 가장 큰 생김새 차이 네 가지를 하나씩 맞춰도 yaw 출력 폭은 0.34~0.40, 넷 다 원인이 아니다.

## 주제

- [데이터와 가중치, 라이선스, 운영자 결정](topics/data-and-licenses.md): 무엇을 받을 수 있고 무엇을 허용하는지, 어떤 결과가 어떤 자산에 의존하는지.
- [gaze 좌표계와 캐시 형식](topics/gaze-and-cache.md): 하나의 좌표계, 데이터셋별 변환, VRGaze 라벨의 탄젠트 격자, 캐시 파일, 마스크.
- [평가 규칙](topics/evaluation-rules.md): 피험자 분할, 지표, 출력 폭의 상한, 별개 조건인 보정, seed, 성공 기준.
- [합성 영상과 실제 영상 사이의 격차](topics/synthetic-real-gap.md): 시도한 순서, 각 시도가 배제한 것, 양방향 압축, 닫힌 합성 경로, 남은 질문.
- [머리와 눈 자산 조사](topics/asset-survey.md): 머리 15개와 눈 17개 자산의 라이선스와 약점.
- [계산 기록](topics/compute.md): 실험별 배치, peak VRAM, 학습 시간, GPU 공유, seed 수.

## 원본

- [research.md](../research.md): 작업 지시서. 세 질문과 단계, 평가 규칙.
- [report.md](../report.md): 결과 보고서. 결정 기록과 자산별 표가 있다.
- [reports/shared-rules.md](../reports/shared-rules.md): Phase 4부터 작업자가 따른 규칙.
- `reports/phase0/`부터 `reports/phase5/`, `reports/followup/`: 작업자 보고서. 라이선스 인용문의 원문 사본은 `reports/phase0/evidence/`와 `reports/phase2/evidence/`에 있다.
