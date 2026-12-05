# 계산 기록

`research.md` 8절은 실험마다 설정, 지표, peak VRAM, 학습 시간, seed 수를 기록하라고 한다. 이 페이지는 실험 하나를 한 행으로 그 값을 모은다. 16 GB는 지금까지 제약이 아니었다. 가장 무거운 조건(DINOv2 ViT-S self-distillation)의 peak VRAM이 6.51 GiB다.

## 기계와 규칙

- GPU는 NVIDIA RTX 5080 한 장, 16 GiB, compute capability `sm_120`이다([CLAUDE.md](../../CLAUDE.md)). 프로젝트 밖의 데스크톱 프로세스가 약 4.2~4.5 GB를 쓴다([shared-rules](../../reports/shared-rules.md), 각 슬라이스 보고서).
- Phase 2의 MPFB2 시험부터 GPU를 쓰는 명령은 `scripts/gpu.sh`로 감싸 실행한다. 이 스크립트는 lock을 잡아서 한 번에 프로젝트 작업 하나만 GPU를 쓰게 한다. 그 전에는 여러 작업자의 학습이 GPU를 나눠 썼고, 그때의 학습 시간은 공유 상태의 값이다.
- peak VRAM은 `torch.cuda.max_memory_allocated`다. 학습 시간은 실행 자신의 로그에서 가져온 wall-clock이고, lock을 기다린 시간은 넣지 않는다.

## 실험별 기록

| 실험 | 스텝당 배치 (누적) | peak VRAM | 학습 시간 | GPU 공유 | seed | 출처 |
| --- | --- | ---: | --- | --- | --- | --- |
| [01 지도학습 기준선](../experiments/01-supervised-baseline.md) | 128쌍, 누적 없음, 20 에폭 | 2.79 GiB | seed 0 72분, seed 1과 2 118분, 171분 | seed 0 단독, seed 1과 2 공유 | 3 | [report.md](../../report.md#지도학습-기준선-vrgaze) |
| [02 합성 전용 기준선](../experiments/02-synthetic-baseline.md) | 단안 256장, 60 에폭(9,360 스텝) | 3.85 GiB | seed당 601~608초 | 보고서에 기록 없음. head-count 보고서는 단독 실행으로 비교했다 | 3, 진단 4개 × 3 | [synthetic-baseline](../../reports/phase2/synthetic-baseline.md) |
| [03 카메라를 맞춘 렌더 파일럿](../experiments/03-matched-render-pilot.md) | 128장, 10,000 스텝 | 1.48~2.04 GiB | seed당 808~1,034초. 렌더 4,000장 84분 | 공유(지도학습 seed 2와 다른 작업자) | 3, 프레임 수와 라벨 배율 점은 1 | [matched-render-pilot](../../reports/phase2/matched-render-pilot.md) |
| [04 합성 머리 수 곡선](../experiments/04-head-count.md) | 단안 256장, 9,360 스텝 | 2.79 GiB | 실행당 11.2~29.2분(중앙값 20.3분) | 모든 실행 공유 | 머리 1개 5, 나머지 3. 실행 20개 | [head-count](../../reports/phase2/head-count.md) |
| [05 MPFB2 머리 여러 개](../experiments/05-mpfb-heads.md) | 128장, 누적 없음, 10,000 스텝 | 2.04 GiB | seed당 323~434초. 렌더 GPU 약 0.6시간, 학습과 분해 약 1.6시간 | lock, 다른 프로젝트 작업 없음 | 조건 5개 × 3 | [mpfb-heads](../../reports/phase2/mpfb-heads.md) |
| [06 렌더된 눈의 기하](../experiments/06-eye-geometry.md) | 128장, 누적 없음, 10,000 스텝 | 2.04 GiB | seed당 430~433초. 게이트와 렌더 0.34시간, 학습 0.36시간 | lock | 3 | [eye-geometry](../../reports/phase2/eye-geometry.md) |
| [07 Teacher 적응](../experiments/07-teacher-adaptation.md) | ViT-S (b) 합성 128장 2회 누적, ViT-S (c) 합성 128장과 실제 128장 2회 누적, ViT-B (b) 4회 누적, ViT-B (c) 8회 누적. 3,000 스텝 | ViT-S (b) 3.40, (c) 6.51, ViT-B (b) 4.46, (c) 5.04 GiB | seed당 ViT-S (b) 11분, (c) 14~28분, ViT-B (b) 15분, (c) 39~40분. 전체 GPU 약 7.4시간 | ViT-S 실행은 대부분 공유, ViT-B (a), (b), (c)는 단독 | 3, 선형 probe는 1 | [report.md](../../report.md#phase-3-결과-teacher-적응), [teacher-adaptation](../../reports/phase3/teacher-adaptation.md) |
| [08 Student 증류](../experiments/08-student-distillation.md) | 256쌍, 누적 없음, 12,000 스텝 | 3.79 GiB | 실행당 11.6~11.9분. 전체 GPU 6.0시간 | lock | 조건 6개 × 3 | [student-distillation](../../reports/phase4/student-distillation.md) |
| [09 기기 간 전이](../experiments/09-device-transfer.md) | 128쌍, 누적 없음. 원본 10,000 스텝, 곡선 6,000 스텝 | 3.88 GiB | 원본 모델 10.2분, 곡선 실행 5.85분, self-training 4.85분. 실행 96개 GPU 8.39시간 | lock, 실행마다 | 3 | [report.md](../../report.md#phase-5-결과-기기-간-전이), [device-transfer](../../reports/phase5/device-transfer.md) |
| [10 VRGaze 라벨의 크기](../experiments/10-label-scale.md) | 학습 없음. CPU로 동공 타원을 맞춤 | GPU 안 씀 | VRGaze 맞춤 한 번 61초(프로세스 10개), Nymeria 맞춤 모두 약 5분, 세션 요약 40초 미만. VRGaze tarball 읽기 몇 분(프로세스 8개) | GPU 안 씀 | 학습 없음. Phase 5 seed 3개의 예측을 다시 읽음. 구간은 피험자 bootstrap 4,000번 | [label-scale](../../reports/followup/label-scale.md) |
| [11 렌더와 실제 영상의 생김새 차이](../experiments/11-appearance-gap.md) | 128장, 누적 없음, 10,000 스텝 | 2.04 GiB, 학습 없는 진단 1.62 GiB | seed당 454~560초. 렌더 반사점 세트 40.9분(64 샘플), 대비 세트 23.7분(32 샘플), Blender 프로세스 3개. 전체 GPU 약 3.2시간 | lock, 요인들의 seed를 번갈아 실행 | 요인 4개 × 3, 선명도는 5 | [appearance-gap](../../reports/followup/appearance-gap.md) |

각 실험의 지표와 결과는 실험 페이지에 있다.

## 비용이 정해진 곳

- 모든 학습에서 GPU가 속도를 정한다. 데이터 로더가 기다리는 시간은 학습 시간의 0.06%~4.2%이고, `nvidia-smi`는 대부분 90%대 사용률을 읽었다(각 슬라이스 보고서의 실행 기록).
- Phase 3에서 ViT-S 한 pass에 256장을 넣으면 다른 작업이 GPU에 있을 때 메모리가 모자랐다. 그래서 gradient 누적으로 128장씩 나눴다. 논문의 배치 256장, 50,000 스텝과 달리 이 프로젝트는 128장, 3,000 스텝이라서 본 라벨 있는 이미지 수가 논문의 3%다([teacher-adaptation](../../reports/phase3/teacher-adaptation.md)).
- Phase 4의 student는 학습 한 번에 11.6분, 3.8 GiB다. CPU 한 스레드에서 양안 한 쌍에 15.2 ms이고, ViT-B teacher는 707 ms다([08](../experiments/08-student-distillation.md)).
- Phase별 GPU 예산은 Phase 3 10시간, Phase 4 8시간, Phase 5 약 10시간이었고, 각각 7.39시간, 6.0시간, 8.39시간을 썼다.
- 후속 시험 appearance-gap은 GPU 5시간 예산에 약 3.2시간을 썼다. 렌더에 1.08시간, 학습에 1.91시간이고, 진단과 시험 렌더 약 0.24시간은 일부 wall time으로 추정했다. label-scale은 GPU를 쓰지 않았다([label-scale](../../reports/followup/label-scale.md), [appearance-gap](../../reports/followup/appearance-gap.md)).
- appearance-gap의 선명도 요인 seed 3개는 seed당 522~560초로 기준 세트(431초)보다 길었다. 작업자는 이 레시피가 배치를 CPU에서 읽고, 그때 다른 작업의 CPU load average가 8~11이었다고 적었다([appearance-gap](../../reports/followup/appearance-gap.md)).
