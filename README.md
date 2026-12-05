# near-gaze

스마트 글래스형 기기의 near-eye 적외선 카메라 영상에서 시선 방향을 추정하는 모델을, 공개 데이터와 16 GB GPU 한 장만으로 어디까지 만들 수 있는지 검증한 프로젝트다. 작업 지시서는 [research.md](research.md), 결과 보고서는 [report.md](report.md)다. `research.md`의 Phase 0부터 5까지가 끝났고, 그 뒤에 운영자가 고른 후속 시험 두 개도 끝났다(2026-12-05).

**VRGaze와 RIT-Eyes에는 라이선스가 없다. Nymeria는 비상업(CC BY-NC 4.0)이다. 모든 실험 수치는 이 자산들에 의존하므로 연구용 결과로만 읽어야 한다.**

## 세 질문과 답

출처는 [report.md 세 질문에 대한 답](report.md#세-질문에-대한-답)이다.

### 1. 공개 데이터 중 무엇을 받아 쓸 수 있고, 라이선스는 무엇을 허용하는가

- 약관 절차 없이 받을 수 있고 상업적 사용도 허용되는 자산은 세 개다. DINOv2와 Aria 공개 gaze 모델(둘 다 Apache 2.0), Swirski eyemodel 렌더러(MIT, 머리 모델 CC0)다.
- 실제 눈 영상 중 약관 없이 받을 수 있는 것은 VRGaze 하나다. 라이선스가 어디에도 없어서 상업적 사용은 불명확하다.
- Aria 계열 데이터는 모두 이메일 제출과 라이선스 동의가 필요하고, 모두 비상업이다. gaze 라벨은 모두 Meta 모델의 출력이다.
- "약관 없이 받을 수 있다", "상업적 사용이 허용된다", "라벨이 타깃 기반 실측이다"를 모두 만족하는 실제 데이터는 찾지 못했다.

자세한 내용은 [데이터와 가중치, 라이선스](docs/topics/data-and-licenses.md)에 있다.

### 2. 합성 데이터, 라벨 없는 실제 영상, foundation model 증류 레시피를 16 GB 한 장으로 재현할 수 있는가

16 GB 한 장으로 레시피 전체를 돌릴 수 있다. 가장 무거운 조건의 peak VRAM이 6.51 GiB다. 다만 라벨을 전혀 쓰지 않으면 오차가 14° 안팎이고, 피험자마다 프레임 9장으로 보정해야 3° 안팎이 된다.

- 합성 라벨에 라벨 없는 실제 영상을 더한 조건 (c)가 합성 라벨만 쓴 조건 (b)보다 나쁘다. DINOv2 ViT-B 기준 14.07 ± 1.48° 대 12.24 ± 0.12°다. 9프레임 보정 뒤에는 (c)가 모든 seed에서 이긴다. 3.12 ± 0.44° 대 4.58 ± 0.29°다.
- 파라미터 71만 개짜리 student가 라벨 없는 teacher를 보정 없이 1.6%, 보정 뒤 5% 안에서 따라간다.
- 병목은 합성 데이터다. 렌더로 학습한 모델은 출력 폭이 실제 시선 범위의 절반에 못 미친다. 카메라 맞춤, 머리 수, 프레임 수, 눈꺼풀, 밝기, 눈의 기하, 선명도, 반사점, 홍채와 흰자의 대비, 잡음을 하나씩 바꿔도 yaw 출력 폭은 0.34~0.42를 벗어나지 않았다.
- 압축은 양방향이다. 실제 라벨로 학습한 모델도 렌더를 좁게 읽는다. 특정 단서 하나가 빠져서가 아니라, 학습 분포를 벗어난 입력에서 출력이 학습 평균 쪽으로 줄어드는 현상과 맞는다(추론).
- VRGaze 라벨은 눈의 회전을 크게 적는다. 라벨 1°가 회전 약 0.85°(yaw)와 0.83°(pitch)라서(추론한 추정), 완벽한 모델의 출력 폭도 1이 아니라 그쯤이다. 이 차이는 렌더 모델의 좁은 출력 폭 중 yaw 격차의 6분의 1쯤만 설명한다.
- 라벨 없는 합성 경로로는 14° 안팎이 한계이고, 3° 안팎으로 가려면 사용자별 9프레임 보정이 필요하다.

출력 폭, 압축, 라벨 크기, 합성 경로의 한계에 대한 마지막 네 항목은 [report.md 후속 시험](report.md#후속-시험)에서 가져왔다. 자세한 내용은 [07 Teacher 적응](docs/experiments/07-teacher-adaptation.md), [08 Student 증류](docs/experiments/08-student-distillation.md), [10 VRGaze 라벨의 크기](docs/experiments/10-label-scale.md), [11 렌더와 실제 영상의 생김새 차이](docs/experiments/11-appearance-gap.md), [합성과 실제의 격차](docs/topics/synthetic-real-gap.md)에 있다.

### 3. 한 기기에서 학습한 모델이 다른 카메라 구성으로 얼마나 옮겨가는가

- Aria Gen 1(Nymeria)로 학습한 모델을 VRGaze에 그대로 옮기면 12.73 ± 0.57°라서 쓸 수 없다. 라벨 없는 VRGaze 영상만으로는 고쳐지지 않는다(AdaBN 19.04°, self-training 14.70°).
- 새 기기의 라벨 있는 피험자로 미세조정하면 5명으로 4.06°, 11명으로 3.32°, 24명으로 2.83°에 이른다. 처음부터 학습하면 5.77°, 4.64°, 3.47°다.
- 원본 모델의 이점은 피험자 24명과 55명 사이에서 사라진다. 55명에서는 2.49° 대 2.48°다.

자세한 내용은 [09 기기 간 전이](docs/experiments/09-device-transfer.md)에 있다.

## 핵심 수치

VRGaze 테스트 피험자 7명, 두 눈, `label_ok`, 프레임 중앙값 (°), seed 3개의 평균 ± 표준편차다. 9프레임 보정은 사용자별 캘리브레이션이라서 별개의 열에 둔다. "없음"은 출처에 그 조건의 수치가 없다는 뜻이다.

| 모델 | 학습에 쓴 라벨 | 보정 없음 | 9프레임 보정 | 페이지 |
| --- | --- | ---: | ---: | --- |
| 영상 없이 정면만 찍기 | 없음 | 18.63 | 없음 | [02](docs/experiments/02-synthetic-baseline.md) |
| ResNet-18, RIT-Eyes S-General 렌더 | 합성 | 16.84 ± 0.34 | 없음 | [02](docs/experiments/02-synthetic-baseline.md) |
| DINOv2 ViT-B (b), 머리 1개 렌더로 미세조정 | 합성 | 12.24 ± 0.12 | 4.58 ± 0.29 | [07](docs/experiments/07-teacher-adaptation.md) |
| DINOv2 ViT-B (c), 렌더와 라벨 없는 실제 영상 | 합성 | 14.07 ± 1.48 | 3.12 ± 0.44 | [07](docs/experiments/07-teacher-adaptation.md) |
| student 0.71M, (c)에서 증류 | 없음(teacher 출력) | 14.30 ± 1.50 | 3.28 ± 0.43 | [08](docs/experiments/08-student-distillation.md) |
| ResNet-18, Nymeria로 학습, 적응 없음 | Nymeria(모델 출력) | 12.73 ± 0.57 | 4.68 ± 0.46 | [09](docs/experiments/09-device-transfer.md) |
| 같은 모델을 VRGaze 5명으로 미세조정 | Nymeria와 VRGaze 5명 | 4.06 ± 0.43 | 2.42 ± 0.20 | [09](docs/experiments/09-device-transfer.md) |
| ResNet-18, VRGaze 5명으로 처음부터 | VRGaze 5명 | 5.77 ± 0.35 | 2.96 ± 0.24 | [09](docs/experiments/09-device-transfer.md) |
| ResNet-18 지도학습 | VRGaze 55명 | 2.84 ± 0.13 | 없음 | [01](docs/experiments/01-supervised-baseline.md) |
| DINOv2 ViT-S 지도학습 | VRGaze 55명 | 2.56 ± 0.12 | 1.53 ± 0.01 | [07](docs/experiments/07-teacher-adaptation.md) |

모든 행은 VRGaze(라이선스 없음)에서 채점했다. S-General 행은 RIT-Eyes(라이선스 없음)에도, Nymeria 행은 Nymeria(CC BY-NC 4.0)에도 의존한다. Nymeria 영상을 VRGaze에 맞추는 방식은 VRGaze 검증 피험자 6명의 라벨로 골랐다. 출처는 [report.md](report.md)의 Phase 1부터 5까지의 결과 절이다. 후속 시험 [10](docs/experiments/10-label-scale.md)과 [11](docs/experiments/11-appearance-gap.md)은 테스트 피험자를 채점하지 않았으므로 이 표에 없다.

## 설치와 실행

저장소는 여유 공간이 3 GiB 미만인 `/cache`에 있다. 큰 파일은 git이 무시하는 세 링크를 거쳐 `/data/near-gaze/`에 둔다. `.venv`, `data`, `runs`가 각각 `/data/near-gaze/venv`, `/data/near-gaze/data`, `/data/near-gaze/runs`를 가리킨다([CLAUDE.md](CLAUDE.md)).

```
scripts/setup.sh
uv run python scripts/check_env.py
scripts/download_data.sh vrgaze
uv run --no-sync python -m near_gaze.datasets.vrgaze prepare --src data/vrgaze --out data/cache/vrgaze/r200s2
scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed 0
uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised
uv run --no-sync pytest -q
```

- `scripts/setup.sh`는 저장 공간 링크를 만들고, 환경을 설치하고, 환경 점검을 돌린다. 다시 실행해도 안전하다.
- `scripts/check_env.py`는 GPU 커널, bf16 학습 한 스텝, 남은 디스크를 점검하고, 실패하면 1로 끝난다. `pyproject.toml`은 `torch`와 `torchvision`을 RTX 5080의 `sm_120` 커널이 든 PyTorch `cu130` 인덱스에 고정한다.
- `scripts/download_data.sh vrgaze`는 약관 절차가 없는 VRGaze(83.15 GB)를 받는다. `rit-eyes`는 RIT-Eyes S-General을 받는다. `nymeria`는 운영자가 약관에 동의하고 받은 링크 파일이 있어야 한다.
- GPU를 쓰는 명령은 `scripts/gpu.sh`를 앞에 붙인다. 이 스크립트가 lock을 잡아 프로젝트 작업 하나만 GPU를 쓰게 한다.
- 렌더 실험은 Blender가 필요하다. `scripts/setup_render.sh`와 `scripts/setup_mpfb.sh`가 설치한다.
- 각 실험을 다시 돌리는 명령은 [실험 페이지](docs/README.md#실험)에 있다.
- Phase 0 보고서의 인용문과 URL은 `python3 scripts/check_phase0.py reports/phase0/*.md report.md`로 다시 확인한다.

## 저장소 구성

```
near_gaze/            gaze.py(좌표계), cache.py(캐시 형식), metrics.py, splits.py, model.py,
                      train.py, evaluate.py, teacher.py, student.py, transfer.py, remote_zip.py
near_gaze/datasets/   데이터셋 어댑터: vrgaze, nymeria, rit_eyes, swirski, mpfb
configs/              실험 설정(.toml)
scripts/              설치, 환경 점검, 다운로드, GPU lock, Blender 렌더, Phase 0 점검
tests/                pytest
reports/phase0~5/     작업자 보고서, 작업 지시서, 라이선스 원문 사본(evidence/)
reports/followup/     후속 시험 보고서와 작업 지시서
docs/                 실험별, 주제별 문서
research.md           작업 지시서
report.md             결과 보고서
data, runs, .venv     /data/near-gaze/ 아래로 가는 링크, git에는 없다
```

`near_gaze/gaze.py`가 하나의 gaze 좌표계를, `near_gaze/cache.py`가 디스크의 샘플 형식을 정의한다. 모든 어댑터, 모델, 지표가 이 두 파일을 거친다([gaze 좌표계와 캐시 형식](docs/topics/gaze-and-cache.md)).

## 더 읽을 곳

- [docs/README.md](docs/README.md): 실험 11개와 주제 6개의 목차.
- [report.md](report.md): 결과 보고서, 운영자의 결정 기록, 자산별 라이선스 표. docs와 다르면 report.md를 따른다.
- [research.md](research.md): 작업 지시서. 세 질문, 단계, 평가 규칙, 멈추고 물어볼 상황.
- `reports/`: 단계별 작업자 보고서. 각 docs 페이지가 해당 보고서를 링크한다.
