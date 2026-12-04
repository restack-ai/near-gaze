# 08. Student 증류 (100만 파라미터 이하)

파라미터 711,331개짜리 student가 라벨 없는 teacher를 보정 없이 1.6%, 9프레임 보정 뒤 5% 안에서 따라간다. 브리프의 두 번째 성공 기준(15% 이내)을 넘는다. 이 경로의 한계는 student가 아니라 teacher다.

## 질문

파라미터 100만 개 이하이고 두 눈이 backbone 하나를 공유하는 student가 teacher의 정확도를 처음 보는 피험자에서 지키는가? `research.md` 6절의 두 번째 성공 기준은 student의 중앙값 오차가 teacher 대비 15% 이내인 것이다. 파라미터 수, FLOPs, CPU 한 스레드 추론 시간도 함께 잰다.

## 설정

- teacher. `teacher_b_distill_pilot`([07](07-teacher-adaptation.md)의 ViT-B (c))은 실제 라벨을 읽지 않았다. 참조로 실제 VRGaze 라벨로 미세조정한 `teacher_s_supervised`(ViT-S)를 쓴다.
- student. 채널 폭을 4분의 1로 줄인 ResNet-18이고 파라미터는 711,331개다. backbone 하나를 두 눈이 공유하고 눈마다 head가 있다. 구조는 후보 네 개 중에서 실제 라벨을 쓰지 않는 시험으로 골랐다. 기준은 검증 피험자의 모든 프레임에서 student와 teacher 예측 사이의 각도다.
- 증류 데이터. VRGaze 학습 피험자 55명의 라벨 없는 영상 507,636쌍이다. teacher 출력은 한 번 계산해 캐시에 둔다. 마스크 없이 모든 프레임을 쓴다.
- 조건. 라벨 없는 teacher에서 증류, 실제 라벨 teacher에서 증류, teacher 없이 실제 라벨로 학습의 세 경로를 각각 직접 회귀 head와 3° 구간 분류와 회귀를 합친 head로 돌린다. 모두 12,000 스텝 × 256쌍이고 마지막 스텝을 쓴다. student seed k는 teacher seed k에서 배운다.
- 평가. VRGaze 테스트 7명, 두 눈, `label_ok`, seed 3개다. 9프레임 보정은 [07](07-teacher-adaptation.md)과 같은 정의이고 별개의 조건이다.
- 실행 전에 정한 것. 2026-12-03 18:38 KST에 성공 판정(seed마다 student 오차를 teacher 오차로 나눈 값이 모두 1.15 이하), 병목 판정 규칙, head 비교 규칙을 적었다. 20:00에 head가 정면을 보고 시작하도록 초기화를 고치고 구조 시험을 다시 돌렸다. 21:00에 테스트에 보낼 설정 여섯 개를 해시로 고정했다. 21:58에 검증 전용 진단 두 개를 더했다.
- 의존 자산. VRGaze(라이선스 없음). 라벨 없는 경로는 teacher를 통해 Swirski 렌더(MIT, CC0 머리)와 DINOv2(Apache 2.0)에도 의존한다. RIT-Eyes와 Nymeria에는 의존하지 않는다.

## 결과

테스트 피험자 7명, `label_ok`, 프레임 중앙값 (°), seed 3개. 출처는 [report.md Phase 4 결과](../../report.md#phase-4-결과-student-증류)다. 아래 두 행은 실제 라벨에 의존하므로 참조다.

| 조건 | teacher, 보정 없음 | student, 보정 없음 | teacher, 9프레임 보정 | student, 9프레임 보정 | 15% 기준 |
| --- | ---: | ---: | ---: | ---: | --- |
| 라벨 없는 teacher(ViT-B (c))에서 증류 | 14.07 ± 1.48 | 14.30 ± 1.50 | 3.12 ± 0.44 | 3.28 ± 0.43 | 둘 다 충족 |
| 참조: 실제 라벨 teacher(ViT-S)에서 증류 | 2.56 ± 0.12 | 2.70 ± 0.06 | 1.53 ± 0.01 | 1.85 ± 0.01 | 보정 없음만 충족 |
| 참조: teacher 없이 실제 라벨로 학습 | 2.56 ± 0.12 | 2.82 ± 0.05 | 1.53 ± 0.01 | 1.93 ± 0.07 | 미충족 |

비용이다. CPU 시간은 Intel Core Ultra 9 285K 성능 코어 하나, 배치 한 쌍이다. 출처는 [report.md](../../report.md#phase-4-결과-student-증류)다.

| 모델 | 파라미터 | 양안 한 쌍(200×200)당 GFLOPs | CPU 한 스레드, 한 쌍당 |
| --- | ---: | ---: | ---: |
| student | 711,331 | 0.57 | 15.2 ms |
| ViT-B teacher | 8,540만 | 92.3 | 707 ms |

검증 피험자 6명에서 잰 student 폭 비교다. 실제 라벨 teacher에서 증류했고 seed 하나다. 테스트 피험자로는 채점하지 않았다. 출처는 [report.md](../../report.md#phase-4-결과-student-증류)다.

| student 폭 | 파라미터 | 검증 프레임 중앙값 (°) |
| --- | ---: | ---: |
| ResNet-18 1/4 폭 | 0.7M | 6.10 |
| ResNet-18 1/2 폭 | 2.8M | 5.73 |
| ResNet-18 원래 폭 | 11.2M | 5.49 |
| teacher (ViT-S) | | 4.53 |

## 의미

출처는 [report.md](../../report.md#phase-4-결과-student-증류)다.

- 라벨 없는 student는 teacher를 그대로 따라간다. 테스트 프레임에서 teacher와의 차이가 중앙값 0.53 ± 0.05°다. 이 경로의 한계는 student가 아니라 teacher다.
- 좋은 teacher를 주면 student는 중앙값을 지키고 꼬리를 잃는다. 실제 라벨 teacher에서 증류하면 보정 없이 5.5% 차이지만, 보정 뒤에는 21% 나쁘고 프레임 95 백분위가 5.13°에서 7.40°로 오른다. 검증 피험자 6명에서는 6.28 ± 0.24° 대 4.53 ± 0.01°로 39% 나쁘다.
- 병목은 55명으로 학습한 작은 CNN이 처음 보는 사람에게 옮겨가는 정도다. student는 학습 피험자에서 teacher를 0.43° 안에서 따라가지만 테스트 피험자에서는 2.13° 벗어난다. 폭을 16배로 늘려도 검증 격차의 39%만 메워진다.
- 같은 크기에서는 증류가 실제 라벨로 직접 학습하는 것보다 낫다. 2.70° 대 2.82°다.
- head 비교. 3° 구간 head는 증류 조건의 테스트 중앙값을 일관되게 바꾸지 않고, 실제 라벨 학습에서는 더 나쁘다(2.98 ± 0.15° 대 2.82 ± 0.05°). 꼬리는 낮춘다. 실제 라벨 teacher 증류에서 프레임 95 백분위가 7.40°에서 6.41°로 내려간다. 배포할 student는 실행 전 규칙대로 직접 회귀 head를 유지한다.
- 작업자의 권고. 장치 모델로 이 student를 쓰고 다음 노력은 teacher에 쓴다. teacher가 좋아지면 student가 손실을 내기 시작하므로, 그때는 파라미터보다 라벨 없는 피험자 수를 늘린다([student-distillation](../../reports/phase4/student-distillation.md)의 Recommendation).

## 확인한 것

- 조정자는 보정 없는 student 수치 네 조건(라벨 없는 증류, 실제 라벨 teacher 증류, 실제 라벨 학습, 구간 head)을 저장된 예측과 캐시 라벨에서 직접 다시 계산했고 모두 일치했다. `tests/test_student.py`의 15개가 통과하고, 그중 하나는 실제 라벨을 바꿔도 라벨 없는 경로의 student가 같게 나오는지 본다. 9프레임 보정 수치, 비용, 폭 비교는 작업자의 측정이고 다시 재지 않았다([report.md](../../report.md#phase-4-결과-student-증류)).
- 작업자는 캐시한 teacher 출력이 Phase 3이 저장한 예측과 모든 검증, 테스트 행에서 0.0000°로 같음을 확인했다. `student.py`를 세 방식으로 고장 내 누수 테스트가 실패하는 것을 봤다.
- 남은 변경 요청 두 건. `near_gaze/model.py`의 head가 정면에서 시작하도록 초기화를 바꾸는 것과, `evaluate`가 student와 teacher 실행을 읽도록 고치는 것이다. 앞의 것은 기준선의 재현 결과를 바꾸므로 적용하지 않았다.
- 실행 기록. 본 실행 18개는 각각 12,000 스텝 × 256쌍, 누적 없음, peak VRAM 3.79 GiB, 11.6~11.9분이다. 모든 작업이 프로젝트 GPU lock을 잡았다. Phase 4 전체에 GPU 6.0시간을 썼다.

## 재실행

```
uv run --no-sync python -m near_gaze.student cache-teacher runs/teacher_b_distill_pilot --seeds 0 1 2
for s in 0 1 2; do uv run --no-sync python -m near_gaze.student train --config configs/student_b_distill.toml --seed $s; done
uv run --no-sync python -m near_gaze.student score runs/student_b_distill/seed0 runs/student_b_distill/seed1 runs/student_b_distill/seed2 --side test
uv run --no-sync python -m near_gaze.student table runs/teacher_b_distill_pilot runs/student_b_distill runs/student_b_distill_bins --side test
uv run --no-sync python -m near_gaze.student compare runs/teacher_b_distill_pilot runs/student_b_distill runs/student_b_distill_bins --side test
uv run --no-sync python -m near_gaze.student cost --config configs/student_b_distill.toml --teacher runs/teacher_b_distill_pilot/seed0 runs/teacher_s_supervised/seed0
```

GPU를 쓰는 명령은 `scripts/gpu.sh`를 앞에 붙인다. 표 전체는 `bash data/_scratch/student-distillation/scripts/collect.sh`가 출력한다.

## 보고서와 실행 폴더

- 보고서: [student-distillation](../../reports/phase4/student-distillation.md)
- 설정: [`configs/student_b_distill.toml`](../../configs/student_b_distill.toml), [`configs/student_b_distill_bins.toml`](../../configs/student_b_distill_bins.toml), [`configs/student_s_distill.toml`](../../configs/student_s_distill.toml), [`configs/student_s_distill_bins.toml`](../../configs/student_s_distill_bins.toml), [`configs/student_labels.toml`](../../configs/student_labels.toml), [`configs/student_labels_bins.toml`](../../configs/student_labels_bins.toml), 구조 시험은 `configs/student_pilot_*.toml`
- 실행 폴더: `runs/student_b_distill/`, `runs/student_b_distill_bins/`, `runs/student_s_distill/`, `runs/student_s_distill_bins/`, `runs/student_labels/`, `runs/student_labels_bins/`, 구조 시험 `runs/student_pilot_*`, 폭 비교 `runs/student_size_half/`와 `runs/student_size_full/`, teacher 출력 캐시 `runs/student_targets/` (로컬 링크 `runs` 아래, git에는 없다)
