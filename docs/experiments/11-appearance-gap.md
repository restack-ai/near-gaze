# 11. 렌더와 실제 영상의 생김새 차이

렌더와 실제 VRGaze 프레임의 가장 큰 생김새 차이 네 가지(선명도, 반사점 고리, 홍채와 흰자의 대비, 잡음)를 하나씩 실제 쪽에 맞춰도 yaw 출력 폭은 0.34~0.40에 머문다. 넷 다 원인이 아니다. 오차를 낮춘 것은 선명도 하나이고, 출력 폭이 아니라 상관을 올려서 낮췄다.

## 질문

렌더로 학습한 모든 모델은 출력이 실제 yaw 범위의 0.35~0.42만 움직인다. 카메라 맞춤, 머리 수, 프레임 수, 눈꺼풀, 밝기, 눈의 기하를 하나씩 바꿨고 출력 폭은 그대로였다. 남은 것은 렌더와 실제 영상의 생김새 차이다. 어떤 생김새 차이가 출력을 누르는가? 아니면 단순한 차이 중에는 원인이 없는가?([kickoff](../../reports/followup/appearance-gap-kickoff.md)) 브리프의 Phase 0부터 5까지가 끝난 뒤에 운영자가 고른 시험이다([report.md 후속 시험](../../report.md#후속-시험)).

## 설정

- 학습 없는 진단. 실제 VRGaze 라벨로 학습한 Phase 1 모델(`runs/vrgaze_supervised`, seed 3개)을 렌더 캐시 세 개에 적용하고, 렌더 라벨에 대한 출력 폭, 상관, 오프셋을 쟀다. 캐시는 Swirski 파일럿, MPFB 머리 20개 × 1,000장, 같은 머리와 프레임의 해부학 눈 세트다.
- 차이 측정. 라벨 없는 이미지 통계 16개로 렌더와 실제 프레임을 비교했다. 실제 쪽은 학습 피험자의 프레임 2,000장, 렌더 쪽은 캐시마다 2,000장이고, 모두 모델이 보는 200 px 영상이다. 차이의 크기는 두 표본 Kolmogorov-Smirnov 거리 D로 쟀다(0은 같은 분포, 1은 겹침 없음).
- 요인. D가 큰 순서로 네 가지를 골라 하나씩 실제 쪽에 맞췄다. 잘린 밝은 화소는 [05](05-mpfb-heads.md)의 look 맞춤 점에서 이미 시험했으므로 뺐다. 다섯 번째인 속눈썹과 눈썹은 시험하지 않았다.
  1. 선명도. 카메라 흐림을 400 px 기준 0~1.5 px에서 1.5~3.0 px로 바꿨다. 렌더는 그대로이고 카메라 look만 바뀐다.
  2. 반사점 고리. LED 반지름을 1 mm에서 4 mm로, 렌더 샘플을 32에서 64로 바꿔 다시 렌더했다.
  3. 홍채와 흰자의 대비. 홍채 albedo를 0.12~0.30에서 0.30~0.50으로, 흰자 albedo를 0.45~0.65에서 0.25~0.45로 바꿔 다시 렌더했다.
  4. 잡음. 카메라 잡음의 범위를 0~0.03에서 0.006~0.012로 바꿨다. 카메라 look만 바뀐다.
- 학습과 평가. 요인마다 MPFB 머리 16개, 16,000장 세트를 다시 만들고 [05](05-mpfb-heads.md)의 프레임 수 점과 같은 레시피(`configs/mpfb_heads20_frames1000.toml`)로 학습했다. 에폭은 학습에서 뺀 머리 4개로 고른다. VRGaze 검증 6명, 두 눈, `label_ok`, seed 3개로 평가했다. 테스트 피험자는 채점하지 않았고, Phase 3 teacher와 Phase 4 student는 다시 돌리지 않았다.
- 실행 전에 정한 것. 2026-12-05 08:50 KST, 첫 GPU 실행 전에 실행 계획과 진단 결과의 의미를 적었다. 09:13 KST, 첫 요인의 학습 전에 판정 규칙과 중단 규칙을 적었고, 요인마다 학습 전에 기대치를 적었다. yaw 출력 폭의 평균이 0.47 이상이고 프레임 중앙값이 13.03° 이하이면 "원인"이다. yaw 출력 폭만 0.47에 이르면 "출력 폭만 움직인다", yaw는 0.47 아래이고 pitch 출력 폭이 0.25 이상이면 "pitch만 움직인다"다. 나머지는 "원인이 아니다"다. 11:04 KST에는 조합 규칙을 적었다. 둘 이상의 요인이 중앙값 13.03° 이하나 yaw 0.47 이상을 내면 그 요인들을 한꺼번에 한 번 돌린다.
- 기준. 맞추지 않은 MPFB 세트는 13.53 ± 0.15°, yaw 출력 폭 0.37, pitch 0.17, 상관 0.85와 0.67이다.
- 의존 자산. VRGaze 프레임에서 나온 모든 수치는 VRGaze(라이선스 없음)에 의존한다. 렌더는 MPFB 2.0.18(코드 GPL-3.0, 출력에는 들어가지 않는다)과 CC0 MakeHuman 자산, 그리고 진단의 파일럿 행에서 Swirski eyemodel(MIT, 머리 CC0)을 쓴다. RIT-Eyes와 Nymeria에는 의존하지 않는다.

![요인별 렌더와 실제 프레임](../images/appearance-gap-look.jpg)

그림. 맨 윗줄은 VRGaze 학습 피험자의 실제 프레임 6장이다. 그 아래 다섯 줄은 같은 계획의 렌더 프레임 6장을 기준 세트(reference), 선명도(1 sharpness), 반사점 고리(2 glints), 홍채와 흰자의 대비(3 iris-sclera), 잡음(4 noise) 세트로 보인 것이다. 모두 각 세트의 카메라 look을 적용한 뒤의 200 px 영상이다. 출처는 appearance-gap 작업자가 만든 [`reports/followup/appearance-gap-look.jpg`](../../reports/followup/appearance-gap-look.jpg)이고 그대로 복사했다. 맨 윗줄의 VRGaze 프레임에는 라이선스가 없다. 렌더는 CC0 MakeHuman 자산으로 만들었다. 조정자는 이 그림에서 요인 하나를 맞춘 렌더가 기준 렌더와 거의 같아 보이고, 어느 것도 실제 프레임처럼 보이지 않는다고 봤다.

## 결과

검증 피험자 6명, 두 눈, `label_ok`, seed 3개. 위 다섯 행은 [report.md 렌더와 실제 영상의 생김새 차이](../../report.md#렌더와-실제-영상의-생김새-차이), 선명도의 seed 5개 행은 [appearance-gap](../../reports/followup/appearance-gap.md)에서 가져왔다.

| 학습 세트 | 프레임 중앙값 (°) | yaw 출력 폭 | pitch 출력 폭 | yaw 상관 | pitch 상관 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 기준: 맞추지 않음 | 13.53 ± 0.15 | 0.37 | 0.17 | 0.85 | 0.67 |
| 선명도: 카메라 흐림을 맞춤 | 13.01 ± 0.45 | 0.39 | 0.19 | 0.87 | 0.71 |
| 선명도, seed 5개 | 12.91 ± 0.43 | 0.40 | 0.19 | 0.87 | 0.71 |
| 조명 반사점 고리를 넣음 | 13.52 ± 0.31 | 0.39 | 0.15 | 0.89 | 0.62 |
| 홍채와 흰자의 대비를 맞춤 | 13.77 ± 0.55 | 0.39 | 0.12 | 0.86 | 0.49 |
| 잡음을 맞춤 | 13.91 ± 0.67 | 0.34 | 0.15 | 0.84 | 0.67 |

학습 없는 진단이다. 실제 라벨로 학습한 Phase 1 모델이 렌더를 읽은 값이고, seed 3개의 평균 ± 표준편차다. 기대 출력 폭은 렌더된 동공이 실제 동공보다 라벨 1°당 얼마나 멀리 움직이는지에서 나온 값이다. 동공을 실제 눈에서처럼 읽는 모델이라면 이 값을 낸다. 비는 측정한 yaw 출력 폭을 기대 출력 폭으로 나눈 값이다. 출처는 [appearance-gap](../../reports/followup/appearance-gap.md)의 1절이다.

| 실제 모델이 읽은 프레임 | yaw 출력 폭 | pitch 출력 폭 | yaw 상관 | 기대 yaw 출력 폭 | yaw 비 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 실제: 검증 6명, slot 0, `label_ok` | 0.93 ± 0.02 | 0.91 ± 0.01 | 0.97 ± 0.00 | | |
| 파일럿 렌더 | 0.56 ± 0.05 | 0.58 ± 0.02 | 0.75 ± 0.02 | 1.39 | 0.40 |
| MPFB 렌더 | 0.38 ± 0.08 | 0.37 ± 0.02 | 0.66 ± 0.07 | 1.38 | 0.28 |
| 해부학 눈 렌더 | 0.39 ± 0.08 | 0.38 ± 0.02 | 0.68 ± 0.07 | 1.38 | 0.28 |

같은 계산으로 합성 모델이 실제 프레임을 읽는 비는 0.51이다. 실제 모델은 MPFB 렌더의 쉬는 시선을 pitch로 약 9° 높게 읽는다(+9.44 ± 2.64°).

렌더와 실제 프레임의 차이는 MPFB 세트 기준 D로 다음 순서다. 출처는 [appearance-gap](../../reports/followup/appearance-gap.md)의 2절이다.

- 차이가 큰 것. 반사점 수(D 0.66, 실제 중앙값 5개, 렌더 0개), 선명도(0.60), 홍채와 흰자 경계의 세기(0.56, 렌더가 2.3배 강하다), 잡음(0.56, 렌더가 훨씬 넓은 범위에서 뽑는다), 잘린 밝은 화소(0.55), 속눈썹과 눈썹 같은 어두운 선(0.50).
- 차이가 없는 것. 프레임 안에서 눈이 차지하는 크기(0.08), 프레임 밝기(0.07), 동공 크기(0.05).
- 반사점 수의 D는 검출기를 한 번 고친 뒤의 값이다. 고치기 전에는 0.57로 선명도 다음이었다. 작업자는 첫 요인의 학습이 시작된 뒤, 그 결과를 보기 전에 고쳤다. 순위는 바뀌었지만 시험한 요인은 같다.

## 의미

출처는 [report.md](../../report.md#렌더와-실제-영상의-생김새-차이)와 [appearance-gap](../../reports/followup/appearance-gap.md)이다.

- 네 요인 모두 원인이 아니다. yaw 출력 폭이 0.34~0.40에 머문다. 실행 전에 적어 둔 규칙에 따른 판정이다.
- 오차를 낮춘 것은 선명도 하나다. seed 5개로 12.91 ± 0.43°이고 기준보다 0.62° 낮다. 출력 폭이 넓어진 것이 아니라 상관이 올라서다. 공유 선형 사상과 피험자 오프셋을 뺀 뒤의 진단 오차도 9.23°에서 8.09°로 준다.
- 반사점 고리는 yaw 상관을 0.89로 올리지만 오차는 그대로다. 홍채와 흰자의 대비를 맞추면 pitch 상관이 0.67에서 0.49로 떨어진다. 작업자는 흰자가 더 이상 홍채의 위아래를 둘러 보여 주지 못하기 때문이라고 읽었고, 이는 추론이다.
- 압축은 양방향이다. 실제 라벨로 학습한 기준선 모델도 MPFB 렌더를 yaw 출력 폭 0.38로 읽는다. 렌더의 동공 이동량으로 보면 1.38이 나와야 하므로 0.28배다. 한쪽 영상으로 학습한 모델은 다른 쪽 영상을 좁게 읽는다.
- 해석(추론). 특정 단서 하나가 빠져서 생기는 압축이 아니다. 입력이 학습 분포를 벗어나면 출력이 학습 평균 쪽으로 줄어드는 일반적인 현상과 맞는다. Phase 5의 기기 간 전이에서도 같은 모습이었다.
- 이 시험이 배제한 것은 네 가지 통계 각각이고, 생김새 차이 전체가 아니다. 조정자가 본 그림에서 요인 하나를 맞춘 렌더는 여전히 실제 프레임처럼 보이지 않는다.
- [10](10-label-scale.md)의 상한으로 읽으면, 완벽하게 회전을 읽는 모델의 VRGaze 출력 폭은 yaw 0.85, pitch 0.83쯤이다. 여기의 모든 세트는 yaw에서 그 상한의 0.40~0.47, pitch에서 0.14~0.23에 이른다. 작업자는 출력 폭을 측정한 그대로 보고했고 상한으로 다시 나누지 않았다.
- 시험하지 않은 것. 속눈썹과 눈썹의 차이(다섯 번째로 큼), 그리고 여러 요인을 한꺼번에 맞춘 조합이다. 조합은 둘 이상의 요인이 도움이 될 때만 돌리기로 했고, 그렇지 않았다.
- 규칙에서 벗어난 곳. 중단 규칙 2는 요인의 변화가 자기 통계의 D를 절반 이하로 낮추지 못하면 그 요인을 빼라고 한다. 반사점(D 0.66에서 0.41)과 홍채와 흰자의 대비(경계 세기 D 0.56에서 0.42)는 이를 넘지 못했다. 작업자는 두 요인을 그래도 시험했고, 그 사실을 보고서에 표시했다.
- 작업자의 권고. 이후의 MPFB 세트에는 카메라 흐림(`[look] blur_px = [1.5, 3.0]`)을 둔다. 비용이 없고 보정 없는 오차를 0.62° 낮춘다. Phase 3 teacher와 Phase 4 student는 선명도가 이미 실제 프레임과 같은 Swirski 파일럿(D 0.06)으로 학습했으므로 다시 돌릴 필요가 없다. 라벨 없이 출력 폭을 고치려면 생김새가 아니라 출력의 크기를 다뤄야 한다. 예를 들어 화면 타깃의 각도 배치 같은 기기에 대한 사실 하나로 출력을 다시 맞출 수 있다. 시도하지 않았다.
- 합성 경로의 결론. report.md는 카메라 맞춤부터 잡음까지 하나씩 바꿨고 yaw 출력 폭이 0.34~0.42를 벗어나지 않았다고 적는다. 라벨 없는 합성 경로로는 14° 안팎이 한계이고, 3° 안팎으로 가려면 사용자별 9프레임 보정이 필요하다. 자세한 내용은 [합성 영상과 실제 영상 사이의 격차](../topics/synthetic-real-gap.md)에 있다.

## 확인한 것

- 조정자는 표의 프레임 중앙값을 실행 파일 17개에서 다시 계산했고 일치했다. 평가 피험자가 검증 6명임을 확인했다. 요인별 렌더 그림을 직접 봤다. 출력 폭과 상관은 작업자의 측정이다([report.md](../../report.md#렌더와-실제-영상의-생김새-차이)).
- 작업자는 새 렌더 두 세트의 20,000장 모두가 `prepare`의 라벨 점검(Blender의 눈 자세와 0.01° 안)을 통과함을 확인했다. 모든 요인 실행의 학습에서 뺀 렌더 머리 오차는 1.63~1.86°로, 학습이 깨졌다고 보는 중단 규칙의 3° 안에 있다(기준 1.62~1.74°).
- 코드는 바꾸지 않았다. `scripts/render_mpfb.py`와 `near_gaze/datasets/mpfb.py`가 이미 요인이 바꾸는 키를 모두 읽는다. `tests/test_mpfb.py`에 테스트 3개(9개 경우)를 더했다. 새 렌더 설정마다 선언한 키만 바꾸고 같은 머리와 프레임을 뽑는지, 새 학습 설정이 실제 라벨을 읽지 않고 검증 6명만 채점하며 기준 레시피와 같은지를 확인한다. 작업자는 테스트마다 동작을 일부러 깨면 실패하는 것을 확인했다. 기존 렌더 설정의 계획 해시 테스트는 그대로 통과한다.
- `uv run --no-sync pytest -q`가 150개 통과했고, 마지막 수정 뒤 `uv run --no-sync pytest -q tests/test_mpfb.py`가 31개 통과했다.
- 실행 기록. 스텝당 128장, 누적 없음, peak VRAM 2.04 GiB, seed당 454~560초다. 진단은 34초에 peak VRAM 1.62 GiB다. Blender 프로세스 3개로 반사점 세트를 40.9분(64 샘플), 대비 세트를 23.7분(32 샘플)에 렌더했다. 모든 실행이 프로젝트 GPU lock을 잡았다. GPU는 5시간 예산 중 약 3.2시간을 썼다(렌더 1.08시간, 학습 1.91시간).

## 재실행

카메라 look만 바꾸는 요인(`blur`, `noise`)은 기본 렌더를 다시 쓰고 `plan`과 `prepare`만 돈다.

```
mkdir -p data/mpfb/app_blur && ln -sfn ../main/frames data/mpfb/app_blur/frames
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_app_blur_vrgaze.toml --out data/mpfb/app_blur
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/app_blur --out data/cache/mpfb/app_blur_h20f1000 --per-head 1000
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_app_blur_heads20_frames1000.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_app_blur_heads20_frames1000
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_app_blur_heads20_frames1000
```

렌더를 바꾸는 요인(`glints`, `iris`)은 자기 폴더에 계획하고 먼저 렌더한 뒤, 위와 같이 `prepare`, 학습, `summary`, `breakdown`을 돈다.

```
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_app_glints_vrgaze.toml --out data/mpfb/app_glints
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/app_glints --per-head 1000 --jobs 3
```

학습 없는 진단과 이미지 통계의 명령은 [appearance-gap](../../reports/followup/appearance-gap.md)의 How to run it에 있다. 그 스크립트는 `data/_scratch/appearance-gap/`에 있고 git에는 없다.

## 보고서와 실행 폴더

- 보고서: [appearance-gap](../../reports/followup/appearance-gap.md), [kickoff](../../reports/followup/appearance-gap-kickoff.md)
- 설정: [`configs/mpfb_app_blur_vrgaze.toml`](../../configs/mpfb_app_blur_vrgaze.toml), [`configs/mpfb_app_glints_vrgaze.toml`](../../configs/mpfb_app_glints_vrgaze.toml), [`configs/mpfb_app_iris_vrgaze.toml`](../../configs/mpfb_app_iris_vrgaze.toml), [`configs/mpfb_app_noise_vrgaze.toml`](../../configs/mpfb_app_noise_vrgaze.toml)(렌더와 카메라 look), [`configs/mpfb_app_blur_heads20_frames1000.toml`](../../configs/mpfb_app_blur_heads20_frames1000.toml), [`configs/mpfb_app_glints_heads20_frames1000.toml`](../../configs/mpfb_app_glints_heads20_frames1000.toml), [`configs/mpfb_app_iris_heads20_frames1000.toml`](../../configs/mpfb_app_iris_heads20_frames1000.toml), [`configs/mpfb_app_noise_heads20_frames1000.toml`](../../configs/mpfb_app_noise_heads20_frames1000.toml)(학습)
- 테스트: [`tests/test_mpfb.py`](../../tests/test_mpfb.py)
- 실행 폴더: `runs/mpfb_app_blur_heads20_frames1000/`, `runs/mpfb_app_glints_heads20_frames1000/`, `runs/mpfb_app_iris_heads20_frames1000/`, `runs/mpfb_app_noise_heads20_frames1000/` (로컬 링크 `runs` 아래, git에는 없다)
- 렌더와 캐시: `data/mpfb/app_glints`, `data/mpfb/app_iris`, `data/cache/mpfb/app_{blur,glints,iris,noise}_h20f1000` (로컬 링크 `data` 아래, git에는 없다)
