<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <img src="assets/readme/hero-light.svg" width="100%" alt="near-gaze: 공개 데이터와 16 GB GPU 한 장으로 만든 near-eye gaze 모델의 오차. 모델 없이 18.63°, 라벨 없는 레시피 14.07°, 9프레임 보정 뒤 3.12°, 실제 라벨 2.84°">
  </picture>
</p>

<p align="center">
  <a href="#결과"><b>결과</b></a> ·
  <a href="#방법"><b>방법</b></a> ·
  <a href="#새-기기에는-라벨이-얼마나-필요한가"><b>기기 간 전이</b></a> ·
  <a href="#빠른-시작"><b>빠른 시작</b></a> ·
  <a href="docs/README.md"><b>문서</b></a> ·
  <a href="report.md"><b>보고서</b></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11-3776ab" alt="Python 3.11">
  <img src="https://img.shields.io/badge/PyTorch-cu130-ee4c2c" alt="PyTorch, cu130 build">
  <img src="https://img.shields.io/badge/GPU-16%20GB%20%C3%97%201-555555" alt="16 GB GPU 한 장">
  <img src="https://img.shields.io/badge/status-research%20only-b45309" alt="연구용 결과">
</p>

스마트 글래스형 기기의 near-eye 적외선 카메라 영상에서 시선 방향을 추정하는 모델을, 공개 데이터와 16 GB GPU 한 장만으로 어디까지 만들 수 있는지 검증한 프로젝트다. 합성 데이터, 라벨 없는 실제 영상, foundation model 증류를 묶은 DistillGaze 레시피를 다시 구현하고, 데이터 라이선스부터 기기 간 전이까지 측정했다.

> [!WARNING]
> VRGaze와 RIT-Eyes에는 라이선스가 없다. Nymeria는 비상업(CC BY-NC 4.0)이다. 모든 실험 수치는 이 자산들에 의존하므로 연구용 결과로만 읽어야 한다.

## 한눈에

| 질문 | 답 |
| --- | --- |
| 공개 데이터 중 무엇을 쓸 수 있는가 | 약관 없이 받을 수 있고, 상업적으로 쓸 수 있고, 타깃 기반 라벨인 실제 데이터는 찾지 못했다. 약관 없이 받는 실제 눈 영상은 VRGaze 하나이고 라이선스가 없다. |
| 레시피를 16 GB 한 장으로 재현할 수 있는가 | 전체가 돌아간다. 가장 무거운 조건의 peak VRAM이 6.51 GiB다. 라벨을 전혀 쓰지 않으면 14° 안팎이고, 사용자마다 프레임 9장으로 보정하면 3° 안팎이다. |
| 다른 기기로 얼마나 옮겨가는가 | 그대로 옮기면 12.73°라 쓸 수 없다. 새 기기 피험자 5명의 라벨로 4.06°, 24명으로 2.83°에 이른다. |

세 답의 근거는 [report.md](report.md#세-질문에-대한-답)에 있다.

## 결과

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/results-dark.svg">
    <img src="assets/readme/results-light.svg" width="100%" alt="학습 조건별 프레임 중앙값 오차. 보정 없는 값과 9프레임 보정 뒤 값을 나란히 보인다. 모든 값은 아래 표에 있다">
  </picture>
</p>

VRGaze 테스트 피험자 7명, 두 눈, `label_ok` 프레임의 중앙값 오차다. seed 3개의 평균이다.

- **라벨 없는 레시피는 보정 없이 14° 안팎에 머문다.** 합성 라벨에 라벨 없는 실제 영상을 더한 조건 (c)는 14.07 ± 1.48°로, 합성 라벨만 쓴 (b)의 12.24 ± 0.12°보다 나쁘다.
- **9프레임 보정을 하면 순서가 뒤집힌다.** (c)가 3.12 ± 0.44°, (b)가 4.58 ± 0.29°다. 실제 라벨로 학습한 ResNet-18은 보정 없이 2.84 ± 0.13°다.
- **작은 student가 teacher를 그대로 따라간다.** 파라미터 71만 개짜리 student가 14.30 ± 1.50°, 보정 뒤 3.28 ± 0.43°다.

<details>
<summary><b>표로 보기</b></summary>

9프레임 보정은 사용자별 캘리브레이션이라서 별개의 열에 둔다. "없음"은 출처에 그 조건의 수치가 없다는 뜻이다.

| 모델 | 학습에 쓴 라벨 | 보정 없음 (°) | 9프레임 보정 (°) | 페이지 |
| --- | --- | ---: | ---: | --- |
| 영상 없이 정면만 찍기 | 없음 | 18.63 | 없음 | [02](docs/experiments/02-synthetic-baseline.md) |
| ResNet-18, RIT-Eyes S-General 렌더 | 합성 | 16.84 ± 0.34 | 없음 | [02](docs/experiments/02-synthetic-baseline.md) |
| DINOv2 ViT-B (b), 머리 1개 렌더로 미세조정 | 합성 | 12.24 ± 0.12 | 4.58 ± 0.29 | [07](docs/experiments/07-teacher-adaptation.md) |
| DINOv2 ViT-B (c), 렌더와 라벨 없는 실제 영상 | 합성 | 14.07 ± 1.48 | 3.12 ± 0.44 | [07](docs/experiments/07-teacher-adaptation.md) |
| student 0.71M, (c)에서 증류 | 없음(teacher 출력) | 14.30 ± 1.50 | 3.28 ± 0.43 | [08](docs/experiments/08-student-distillation.md) |
| ResNet-18, Nymeria로 학습, 적응 없음 | Nymeria(모델 출력) | 12.73 ± 0.57 | 4.68 ± 0.46 | [09](docs/experiments/09-device-transfer.md) |
| 같은 모델을 VRGaze 5명으로 미세조정 | Nymeria와 VRGaze 5명 | 4.06 ± 0.43 | 2.42 ± 0.20 | [09](docs/experiments/09-device-transfer.md) |
| ResNet-18 지도학습 | VRGaze 55명 | 2.84 ± 0.13 | 없음 | [01](docs/experiments/01-supervised-baseline.md) |
| DINOv2 ViT-S 지도학습 | VRGaze 55명 | 2.56 ± 0.12 | 1.53 ± 0.01 | [07](docs/experiments/07-teacher-adaptation.md) |

모든 행은 VRGaze(라이선스 없음)에서 채점했다. S-General 행은 RIT-Eyes(라이선스 없음)에도, Nymeria 행은 Nymeria(CC BY-NC 4.0)에도 의존한다. Nymeria 영상을 VRGaze에 맞추는 방식은 VRGaze 검증 피험자 6명의 라벨로 골랐다. 출처는 [report.md](report.md)의 Phase 1부터 5까지의 표다.

</details>

## 방법

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/pipeline-dark.svg">
    <img src="assets/readme/pipeline-light.svg" width="100%" alt="레시피의 단계와 단계별 오차. 합성 렌더와 라벨 없는 실제 프레임으로 teacher를 적응시키고, student로 증류하고, 사용자마다 9프레임으로 보정한다">
  </picture>
</p>

1. **합성 렌더.** 카메라 시점을 VRGaze에 맞춰 렌더링한다. 시선 라벨은 여기서만 온다. ([03](docs/experiments/03-matched-render-pilot.md), [05](docs/experiments/05-mpfb-heads.md))
2. **Teacher 적응.** DINOv2 ViT-B를 합성 라벨로 학습하면서, 라벨 없는 실제 영상 507,636쌍으로 self-distillation을 건다. ([07](docs/experiments/07-teacher-adaptation.md))
3. **Student 증류.** 폭을 4분의 1로 줄인 ResNet-18(파라미터 711,331개)이 teacher의 출력을 배운다. CPU 한 스레드에서 양안 한 쌍에 15.2 ms다. ([08](docs/experiments/08-student-distillation.md))
4. **사용자별 보정.** 피험자마다 라벨 있는 프레임 9장으로 yaw와 pitch의 affine 변환을 맞춘다. 별개의 조건으로 보고한다. ([평가 규칙](docs/topics/evaluation-rules.md))

실제 라벨은 라벨 없는 조건의 학습에도 모델 선택에도 쓰지 않는다. 라벨이 닿으면 실패하는 테스트가 있다.

## 새 기기에는 라벨이 얼마나 필요한가

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/transfer-dark.svg">
    <img src="assets/readme/transfer-light.svg" width="100%" alt="새 기기의 라벨 있는 피험자 수에 따른 오차. Aria 모델에서 미세조정하면 1명부터 24명까지 처음부터 학습한 것보다 낮고 55명에서 같아진다">
  </picture>
</p>

Project Aria(Nymeria)로 학습한 모델을 카메라 구성이 다른 VRGaze로 옮겼다.

- **라벨 없이는 옮겨가지 않는다.** 적응 없이 12.73 ± 0.57°이고, 라벨 없는 VRGaze 영상으로 적응해도 낫지 않다(AdaBN 19.04°, self-training 14.70°).
- **라벨이 조금만 있어도 원본 모델의 가치가 크다.** 피험자 1명일 때 8.35° 대 13.20°, 5명일 때 4.06° 대 5.77°다.
- **이점은 24명과 55명 사이에서 사라진다.** 55명에서는 2.49° 대 2.48°다.

<details>
<summary><b>표로 보기</b></summary>

보정 없는 프레임 중앙값 (°), VRGaze 테스트 피험자 7명, seed 3개. 출처는 [report.md Phase 5 결과](report.md#phase-5-결과-기기-간-전이)다.

| 라벨 있는 피험자 수 | 1 | 2 | 5 | 11 | 24 | 55 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nymeria 모델에서 미세조정 | 8.35 ± 1.68 | 7.33 ± 1.54 | 4.06 ± 0.43 | 3.32 ± 0.19 | 2.83 ± 0.53 | 2.49 ± 0.20 |
| 처음부터 학습 | 13.20 ± 2.94 | 10.55 ± 1.37 | 5.77 ± 0.35 | 4.64 ± 0.32 | 3.47 ± 0.56 | 2.48 ± 0.02 |

Nymeria의 라벨은 Meta 모델의 출력이고 CC BY-NC 4.0이다.

</details>

## 풀지 못한 것

렌더로 학습한 모델은 실제 눈을 따라가기는 하지만 출력이 실제 시선 범위의 절반에 못 미치게 움직인다. yaw 출력 폭이 0.34~0.42다. 아래를 하나씩 바꿨고 출력 폭은 움직이지 않았다.

| 바꾼 것 | 결과 | 페이지 |
| --- | --- | --- |
| 카메라 시점 맞춤 | 17.12° → 13.89° (검증 피험자). 출력 폭은 좁은 채다 | [03](docs/experiments/03-matched-render-pilot.md) |
| 머리 수 (1 → 16 → 64) | 오프셋만 줄고 오차는 그대로다 | [05](docs/experiments/05-mpfb-heads.md) |
| 눈의 기하를 해부학 값에 맞춤 | 원인이 아니다 | [06](docs/experiments/06-eye-geometry.md) |
| 선명도, 조명 반사점, 대비, 잡음 | 넷 다 원인이 아니다. 선명도만 오차를 0.62° 낮춘다 | [11](docs/experiments/11-appearance-gap.md) |

압축은 양방향이다. 실제 라벨로 학습한 모델도 렌더를 좁게 읽는다. VRGaze 라벨 자체도 눈의 회전을 크게 적어서, 완벽한 모델의 출력 폭은 yaw 0.85, pitch 0.83쯤이다([10](docs/experiments/10-label-scale.md)). 전체 경과는 [합성과 실제의 격차](docs/topics/synthetic-real-gap.md)에 있다.

<details>
<summary><b>렌더와 실제 프레임 비교</b></summary>

<p align="center">
  <img src="docs/images/mpfb-heads-gate.jpg" width="100%" alt="MPFB 렌더와 실제 VRGaze 프레임을 번갈아 놓은 비교">
</p>

홀수 줄이 MPFB 렌더, 짝수 줄이 가장 가까운 라벨의 실제 VRGaze 프레임이다. 실제 프레임은 VRGaze에서 왔고 라이선스가 없다. 출처는 [05](docs/experiments/05-mpfb-heads.md)다.

</details>

## 빠른 시작

```bash
scripts/setup.sh                                   # 저장 공간 링크, 환경 설치, 환경 점검
scripts/download_data.sh vrgaze                    # VRGaze 83.15 GB, 약관 절차 없음
uv run --no-sync python -m near_gaze.datasets.vrgaze prepare --src data/vrgaze --out data/cache/vrgaze/r200s2
scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed 0
uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised
uv run --no-sync pytest -q
```

- 저장소는 여유 공간이 작은 `/cache`에 있다. 큰 파일은 git이 무시하는 세 링크 `.venv`, `data`, `runs`를 거쳐 `/data/near-gaze/`에 둔다([CLAUDE.md](CLAUDE.md)).
- GPU를 쓰는 명령은 `scripts/gpu.sh`를 앞에 붙인다. 이 스크립트가 lock을 잡아 한 번에 작업 하나만 GPU를 쓰게 한다.
- `pyproject.toml`은 `torch`와 `torchvision`을 RTX 5080의 `sm_120` 커널이 든 PyTorch `cu130` 인덱스에 고정한다. `scripts/check_env.py`가 이를 점검한다.
- 렌더 실험은 Blender가 필요하다. `scripts/setup_render.sh`와 `scripts/setup_mpfb.sh`가 설치한다.
- Nymeria는 운영자가 약관에 동의하고 받은 링크 파일이 있어야 받을 수 있다.
- 각 실험을 다시 돌리는 명령은 [실험 페이지](docs/README.md#실험)에 있다.

## 문서

| # | 실험 | 한 줄 결과 |
| --- | --- | --- |
| 01 | [지도학습 기준선](docs/experiments/01-supervised-baseline.md) | 실제 라벨로 2.84 ± 0.13° |
| 02 | [합성 전용 기준선](docs/experiments/02-synthetic-baseline.md) | 공개 합성 세트로 16.84 ± 0.34°, 정면만 찍으면 18.63° |
| 03 | [카메라 맞춤 렌더 파일럿](docs/experiments/03-matched-render-pilot.md) | 시점을 맞추면 13.89 ± 0.25° (검증 피험자) |
| 04 | [머리 수 곡선](docs/experiments/04-head-count.md) | 합성 머리 1개는 20개보다 약 2° 나쁘다 |
| 05 | [MPFB2 머리 여러 개](docs/experiments/05-mpfb-heads.md) | 머리 16개로 14.33 ± 0.61°. 머리 수는 병목이 아니다 |
| 06 | [눈 기하 시험](docs/experiments/06-eye-geometry.md) | 해부학 값에 맞춰도 13.71 ± 0.46° |
| 07 | [Teacher 적응](docs/experiments/07-teacher-adaptation.md) | 14.07 ± 1.48°, 9프레임 보정 뒤 3.12 ± 0.44° |
| 08 | [Student 증류](docs/experiments/08-student-distillation.md) | 0.71M student가 14.30 ± 1.50°, 보정 뒤 3.28 ± 0.43° |
| 09 | [기기 간 전이](docs/experiments/09-device-transfer.md) | 적응 없이 12.73 ± 0.57°, 피험자 5명으로 4.06 ± 0.43° |
| 10 | [VRGaze 라벨의 크기](docs/experiments/10-label-scale.md) | 라벨 1°가 회전 약 0.85°(yaw)와 0.83°(pitch)다 |
| 11 | [생김새 차이](docs/experiments/11-appearance-gap.md) | 네 요인 모두 출력 폭을 넓히지 못한다 |

주제별 문서는 [데이터와 라이선스](docs/topics/data-and-licenses.md), [gaze 좌표계와 캐시 형식](docs/topics/gaze-and-cache.md), [평가 규칙](docs/topics/evaluation-rules.md), [합성과 실제의 격차](docs/topics/synthetic-real-gap.md), [머리와 눈 자산 조사](docs/topics/asset-survey.md), [계산 자원 기록](docs/topics/compute.md)이다. 전체 목차는 [docs/README.md](docs/README.md)에 있다.

- [report.md](report.md)는 결과 보고서, 운영자의 결정 기록, 자산별 라이선스 표다. docs와 다르면 report.md를 따른다.
- [research.md](research.md)는 작업 지시서다.
- `reports/`는 단계별 작업자 보고서다. 각 docs 페이지가 해당 보고서를 링크한다.

<details>
<summary><b>저장소 구성</b></summary>

```
near_gaze/            gaze.py(좌표계), cache.py(캐시 형식), metrics.py, splits.py, model.py,
                      train.py, evaluate.py, teacher.py, student.py, transfer.py, remote_zip.py
near_gaze/datasets/   데이터셋 어댑터: vrgaze, nymeria, rit_eyes, swirski, mpfb
configs/              실험 설정(.toml)
scripts/              설치, 환경 점검, 다운로드, GPU lock, Blender 렌더, README 그림, Phase 0 점검
tests/                pytest
reports/phase0~5/     작업자 보고서, 작업 지시서, 라이선스 원문 사본(evidence/)
reports/followup/     후속 시험 보고서와 작업 지시서
docs/                 실험별, 주제별 문서
assets/readme/        이 README의 그림. scripts/make_readme_figures.py가 만든다
research.md           작업 지시서
report.md             결과 보고서
data, runs, .venv     /data/near-gaze/ 아래로 가는 링크, git에는 없다
```

`near_gaze/gaze.py`가 하나의 gaze 좌표계를, `near_gaze/cache.py`가 디스크의 샘플 형식을 정의한다. 모든 어댑터, 모델, 지표가 이 두 파일을 거친다.

</details>

## 자산과 라이선스

이 저장소의 코드에는 아직 라이선스 파일이 없다. 아래는 결과가 의존하는 외부 자산이다. 전체 표와 원문 링크는 [데이터와 라이선스](docs/topics/data-and-licenses.md)에 있다.

| 자산 | 쓰임 | 라이선스 |
| --- | --- | --- |
| VRGaze | 1차 측정 기기의 실제 눈 영상과 타깃 기반 라벨 | 없음. 상업적 사용 불명확 |
| Nymeria (Project Aria) | 2차 기기. 라벨은 Meta 모델의 출력 | CC BY-NC 4.0 |
| RIT-Eyes S-General | 공개 합성 세트 | 없음 |
| DINOv2 | teacher의 backbone | Apache 2.0 |
| Swirski eyemodel | 머리 1개 렌더러 | MIT, 머리 모델 CC0 |
| MPFB2 (MakeHuman) | 머리 여러 개 렌더 | 자산 CC0, 코드 GPL-3.0 |

README의 그림은 `python3 scripts/make_readme_figures.py`로 다시 만든다. 그림의 수치가 `report.md`에 없으면 스크립트가 멈춘다.
