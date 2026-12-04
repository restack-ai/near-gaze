# 07. Teacher 적응 (DistillGaze 재구현, DINOv2)

DistillGaze의 teacher 적응을 16 GB 한 장에서 다시 구현했다. 라벨을 전혀 쓰지 않으면 합성 라벨에 라벨 없는 실제 영상을 더한 조건 (c)가 합성 라벨만 쓴 조건 (b)보다 나쁘다(ViT-B 14.07° 대 12.24°). 피험자마다 9프레임으로 보정하면 (c)가 모든 seed에서 이긴다(3.12° 대 4.58°).

## 질문

합성 데이터에만 라벨을 쓰고 라벨 없는 실제 영상으로 self-distillation하는 레시피를 16 GB GPU 한 장과 공개 데이터로 재현할 수 있는가? 재현하면 오차는 어느 수준인가? `research.md` 6절의 첫 성공 기준은 (c)가 (b)보다 처음 보는 피험자에서 일관되게 낮은 것이다.

## 설정

- backbone. DINOv2 ViT-S/14와 ViT-B/14(Apache 2.0)다. 논문의 DINOv3는 운영자가 라이선스에 동의하지 않아서 쓰지 않았다.
- 합성 라벨. VRGaze 카메라 추정치로 렌더한 Swirski 파일럿 세트(머리 1개, 4,000장, [03](03-matched-render-pilot.md))다. 시작 전 seed 0 검증에서 S-General과 두 세트 혼합을 비교했고, 실행 전에 적은 규칙대로 파일럿 세트를 골랐다.
- 라벨 없는 실제 영상. VRGaze 학습 피험자 55명의 507,636쌍이다. 마스크는 라벨에서 나오므로 마스크 없이 모든 프레임을 쓴다.
- 조건. (a) backbone 고정, 선형 층만 학습(ridge 회귀, 결정적이라 실행 1개). (b) 합성 라벨로 미세조정. (c) 합성 라벨과 라벨 없는 실제 영상, EMA teacher를 보고한다. 참조로 실제 라벨 미세조정을 둔다.
- 학습. 모든 조건이 3,000 스텝이고 마지막 스텝을 쓴다. 실제 라벨은 라벨 없는 조건의 학습에도 모델 선택에도 닿지 않는다.
- 평가. VRGaze 테스트 7명, 두 눈, `label_ok`, seed 3개다. 9프레임 보정은 피험자마다 라벨 있는 프레임 9장으로 yaw와 pitch의 affine 변환(숫자 6개)을 맞추고 나머지 프레임에서 채점한 값이다. 20번 뽑아 평균한다. 사용자별 캘리브레이션이므로 보정 없는 수치와 별개의 조건이다.
- 실행 전에 정한 것. 2026-12-03 01:30 KST에 선택 규칙, 라벨 규칙, 성공 판정(모든 (c) seed가 모든 (b) seed보다 낮아야 한다)을 적었다. 02:17에 테스트에 보낼 ViT-S 설정을 해시로 고정했다. 02:47에 보정 조건을 더했다. 검증 결과를 본 뒤, 테스트 점수를 보기 전이다. 04:16에 ViT-B와 눈별 pseudo-label ablation을, 04:37에 눈별 pseudo-label의 테스트 채점을 고정했다.
- 의존 자산. VRGaze(라이선스 없음). 시작 전 비교의 S-General 수치는 RIT-Eyes(라이선스 없음)에도 의존한다. Swirski 렌더와 DINOv2는 상업적으로 깨끗하다.

## 결과

테스트 피험자 7명, `label_ok`, 프레임 중앙값 (°), seed 3개. 출처는 [report.md Phase 3 결과](../../report.md#phase-3-결과-teacher-적응)다.

| 조건 | ViT-S, 보정 없음 | ViT-S, 9프레임 보정 | ViT-B, 보정 없음 | ViT-B, 9프레임 보정 |
| --- | ---: | ---: | ---: | ---: |
| (a) backbone 고정, 선형 층만 학습 | 14.83 | 14.21 | 13.75 | 12.49 |
| (b) 합성 라벨로 미세조정 | 13.61 ± 0.48 | 5.48 ± 0.44 | 12.24 ± 0.12 | 4.58 ± 0.29 |
| (c) 합성 라벨과 라벨 없는 실제 영상 | 15.41 ± 1.38 | 3.56 ± 0.77 | 14.07 ± 1.48 | 3.12 ± 0.44 |
| 참조: 실제 라벨로 미세조정 | 2.56 ± 0.12 | 1.53 ± 0.01 | 측정 안 함 | 측정 안 함 |

- (a)는 결정적이라 실행이 하나다.
- ViT-B의 실제 라벨 참조는 검증 피험자에서만 쟀고, seed 하나에 4.47°다. 같은 피험자에서 ViT-S는 4.53 ± 0.01°다.
- 논문 방식의 눈별 pseudo-label을 쓴 (c)는 ViT-S 테스트에서 보정 없이 16.04 ± 2.71°, 9프레임 보정 뒤 4.38 ± 0.90°다([teacher-adaptation](../../reports/phase3/teacher-adaptation.md)).

실행 기록이다. 출처는 [report.md](../../report.md#phase-3-결과-teacher-적응)다.

| 조건 | peak VRAM | seed당 학습 시간 | 스텝당 구성 |
| --- | ---: | ---: | --- |
| ViT-S (b) | 3.40 GiB | 11분 | 합성 128장, 2회 누적 |
| ViT-S (c) | 6.51 GiB | 14~28분, GPU 공유 | 합성 128장과 실제 128장, 2회 누적 |
| ViT-B (b) | 4.46 GiB | 15분 | 합성 128장, 4회 누적 |
| ViT-B (c) | 5.04 GiB | 39~40분 | 합성 128장과 실제 128장, 8회 누적 |

## 의미

출처는 [report.md](../../report.md#phase-3-결과-teacher-적응)다.

- 브리프 6절의 첫 성공 기준은 넘지 못했다. 보정 없는 조건에서 (c)의 모든 seed가 (b)의 모든 seed와 같거나 높다. ViT-S와 ViT-B 모두 그렇다.
- 보정 조건에서는 반대다. (c)의 모든 seed가 (b)의 모든 seed보다 낮다. ViT-B는 가장 나쁜 (c)가 3.62°, 가장 좋은 (b)가 4.24°다.
- 오프셋만 보정하면 거의 나아지지 않는다. ViT-S에서 (b) 11.79°, (c) 13.58°다. 문제가 오프셋이 아니라 출력 폭이기 때문이다. ViT-B (b)의 출력은 실제 yaw의 45%, pitch의 32%만큼만 움직인다.
- (c)가 하는 일은 출력이 눈을 따라가는 정도를 높이는 것이다. ViT-B의 pitch 상관이 0.86에서 0.94로 오른다. 출력 폭은 오히려 조금 줄어서 보정 없는 오차가 나빠진다.
- 사전학습 backbone은 합성에서 실제로의 전이를 돕지 않았다. 검증 피험자에서 ViT-S (b)는 13.93°, 처음부터 학습한 ResNet-18은 13.89°다. 실제 라벨로는 테스트에서 ViT-S가 2.56 ± 0.12°, ResNet-18이 2.84 ± 0.13°다.
- 라벨 없는 모델 선택 신호가 있다. 작업자 측정으로는 라벨 없는 실제 프레임에서 예측이 퍼진 정도가 테스트 오차와 r = -0.84로 움직인다(실행 15개). 학습에서 뺀 렌더의 오차는 어떤 실행도 가려내지 못한다.
- 논문과의 비교는 방향성 참고다. 논문의 모든 수치는 9프레임 보정 뒤의 값이다. 논문에서 (b)에 해당하는 조건이 E50U50 2.01°, (c)가 1.33°로 34% 낮다. 여기서는 보정 조건의 프레임 중앙값이 ViT-B에서 4.58°에서 3.12°로 32% 낮다. 지표, 기기, 데이터, backbone이 달라서 절대값은 비교할 수 없다.
- 논문과 다른 점. backbone이 DINOv2다. 합성 데이터가 머리 1개의 4,000장이다(논문은 998명분 165,000장). 라벨 없는 실제 영상이 55명이다(논문은 1,825명). 학습이 128장씩 3,000 스텝이다(논문은 256장씩 최대 50,000 스텝). 합성 세트가 단안이라 눈별 head를 쓴다. 전체 목록은 [teacher-adaptation](../../reports/phase3/teacher-adaptation.md)의 Departures 절에 있다.

## 확인한 것

출처는 [report.md 조정자가 확인한 것](../../report.md#조정자가-확인한-것)이다.

- 조정자는 표의 보정 없는 수치를 저장된 예측과 캐시 라벨에서 직접 다시 계산했고, 모두 일치했다.
- 조정자는 9프레임 보정을 별도 코드로 다시 구현했다. ViT-S (b) 5.63 ± 0.43°, (c) 3.68 ± 0.80°, ViT-B (b) 4.72 ± 0.27°, (c) 3.24 ± 0.51°가 나왔다. 작업자 수치와 0.15° 안에서 맞고 seed별 순서도 같다. 위 표는 작업자의 수치다.
- 테스트에 쓴 설정 파일은 고정 시점의 해시와 일치한다. `near_gaze/teacher.py`는 마지막 실행 뒤에 docstring 한 줄이 바뀌었고 그 밖의 차이는 없다.
- 전체 테스트 94개가 통과한다. `tests/test_teacher.py`는 실제 라벨만 다른 두 캐시로 학습해 가중치가 같은지 본다. 작업자는 `teacher.py`를 세 방식으로 고장 내 이 테스트가 실패하는 것을 봤다.
- 출력 폭, 상관, 원인 해석은 작업자의 측정과 추론이고 조정자가 다시 재지 않았다.

## 재실행

```
for s in 0 1 2; do uv run --no-sync python -m near_gaze.teacher train --config configs/teacher_b_distill_pilot.toml --seed $s; done
uv run --no-sync python -m near_gaze.teacher score runs/teacher_b_distill_pilot/seed0 runs/teacher_b_distill_pilot/seed1 runs/teacher_b_distill_pilot/seed2 --side test
uv run --no-sync python -m near_gaze.teacher table runs/teacher_b_probe_pilot runs/teacher_b_synft_pilot runs/teacher_b_distill_pilot --side test
PYTHONPATH=. uv run --no-sync python data/_scratch/teacher-adaptation/scripts/calibrate.py test runs/teacher_b_synft_pilot runs/teacher_b_distill_pilot
```

다른 조건은 같은 명령에 해당 설정을 넣는다. 테스트 표 전체는 `bash data/_scratch/teacher-adaptation/scripts/collect.sh test`가 출력한다. GPU를 쓰는 명령은 `scripts/gpu.sh`를 앞에 붙인다.

## 보고서와 실행 폴더

- 보고서: [teacher-adaptation](../../reports/phase3/teacher-adaptation.md), backbone 라이선스는 [Phase 0 backbones](../../reports/phase0/backbones.md)
- 설정: [`configs/teacher_s_probe_pilot.toml`](../../configs/teacher_s_probe_pilot.toml), [`configs/teacher_s_synft_pilot.toml`](../../configs/teacher_s_synft_pilot.toml), [`configs/teacher_s_distill_pilot.toml`](../../configs/teacher_s_distill_pilot.toml), [`configs/teacher_s_supervised.toml`](../../configs/teacher_s_supervised.toml), [`configs/teacher_b_probe_pilot.toml`](../../configs/teacher_b_probe_pilot.toml), [`configs/teacher_b_synft_pilot.toml`](../../configs/teacher_b_synft_pilot.toml), [`configs/teacher_b_distill_pilot.toml`](../../configs/teacher_b_distill_pilot.toml), [`configs/teacher_b_supervised.toml`](../../configs/teacher_b_supervised.toml), [`configs/teacher_s_distill_pilot_pereye.toml`](../../configs/teacher_s_distill_pilot_pereye.toml)
- 실행 폴더: `runs/teacher_s_*`와 `runs/teacher_b_*` (로컬 링크 `runs` 아래, git에는 없다)
