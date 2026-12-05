# gaze 좌표계와 캐시 형식

모든 데이터셋 어댑터, 모델, 지표는 하나의 gaze 좌표계와 하나의 디스크 형식을 거친다. 좌표계는 [`near_gaze/gaze.py`](../../near_gaze/gaze.py), 형식은 [`near_gaze/cache.py`](../../near_gaze/cache.py)에 정의돼 있다.

## 좌표계

gaze는 머리 좌표계의 단위 벡터다. +x가 피험자의 왼쪽, +y가 위, +z가 정면이다([report.md 데이터 캐시](../../report.md#데이터-캐시)). Project Aria의 Central Pupil Frame과 같은 축이다([aria-sample](../../reports/phase1/aria-sample.md)).

`near_gaze/gaze.py`의 함수는 다음과 같다.

- `from_yaw_pitch(yaw, pitch)`. 라디안 각도를 단위 벡터로 바꾼다. yaw가 양수면 피험자의 왼쪽, pitch가 양수면 위를 본다.
- `from_tangents(tan_yaw, tan_pitch)`. Aria는 x/z와 y/z를 각도의 탄젠트로 저장한다. 그 탄젠트를 받는다.
- `mirror(v)`. 눈 이미지를 좌우 반전했을 때의 gaze를 준다.
- `angular_error_deg(a, b)`. 두 방향 사이의 각도를 도 단위로 준다.

## 데이터셋별 변환

VRGaze, RIT-Eyes, Nymeria, 렌더 캐시의 변환에는 실제 행으로 만든 단위 테스트가 있고, 부호를 뒤집으면 실패한다. Aria MPS 형식은 어댑터 없이 `scripts/aria_sample_check.py`로 확인했다.

| 데이터셋 | 원본 라벨 | 변환 | 근거 |
| --- | --- | --- | --- |
| VRGaze | yaw, pitch(도). yaw 양수가 피험자의 오른쪽, pitch 양수가 위 | `gaze.from_yaw_pitch(-yaw, pitch)` | 68명 양안의 동공 위치와 동공 원형도로 쟀다. 파일 이름의 `_L`이 실제 왼쪽 눈이라는 가정이 하나 남는다([vrgaze 어댑터](../../reports/phase1/vrgaze.md)) |
| RIT-Eyes | 머리 좌표계의 az, el(도). az 양수가 피험자의 왼쪽, el 양수가 위 | `gaze.from_yaw_pitch(radians(az), radians(el))` | 480프레임에서 라벨을 렌더된 동공에 투영해 확인했다. 렌더러의 도움말은 el 양수가 아래라고 적지만 영상은 위다([rit-eyes 어댑터](../../reports/phase1/rit-eyes.md)) |
| Nymeria (Aria Gen 1) | 눈별 yaw 탄젠트와 공통 pitch, CPF | `gaze.from_tangents((tan l + tan r) / 2, tan p)` | projectaria-tools와 54,362행에서 1.08e-5° 안에서 같다([nymeria 어댑터](../../reports/phase1/nymeria.md)) |
| Aria MPS 예전 형식 | yaw, pitch, 탄젠트 정의 | `gaze.from_tangents(tan(yaw), tan(pitch))` | 이 열을 `from_yaw_pitch`로 읽으면 최대 1.60° 틀린다([aria-sample](../../reports/phase1/aria-sample.md)) |
| Swirski, MPFB 렌더 | Blender의 눈 자세 | 라벨은 visual axis다. 광축을 인구 평균 kappa(코 쪽 5°, 위 1.5°)만큼 돌린 값이고, 광축은 `extra_optical_axis`에 둔다 | `prepare`가 모든 프레임의 눈 자세를 계획한 광축과 0.01° 안에서 대조한다([matched-render-pilot](../../reports/phase2/matched-render-pilot.md), [mpfb-heads](../../reports/phase2/mpfb-heads.md)) |

VRGaze의 yaw 부호 가정은 [02](../experiments/02-synthetic-baseline.md)의 합성 모델이 실제 라벨과 yaw 상관 +0.86을 보여 맞는 쪽으로 확인됐다.

## VRGaze 라벨은 탄젠트 격자 위에 있다

후속 시험 [10 VRGaze 라벨의 크기](../experiments/10-label-scale.md)가 VRGaze가 화면의 타깃을 각도로 바꾸는 방식을 찾았다. 출처는 [report.md VRGaze 라벨의 크기](../../report.md#vrgaze-라벨의-크기)와 [label-scale](../../reports/followup/label-scale.md)이다.

- 고정 타깃 라벨은 축마다 atan(k / 36.8)에 놓이고, k는 -17부터 17까지의 정수다. 평면 위 격자를 두 개의 탄젠트로 읽은 값이다. 가장 큰 라벨은 두 축 모두 ±24.7949°다.
- 논문은 "헤드셋의 알려진 기하"로 변환했다고만 적는다. 기준점이 눈인지 헤드셋 중앙인지는 어디에도 없다. GazeShift 코드에는 쓰이지 않는 격자(45°까지 32칸)가 있고, 그 격자는 atan(k / 32)를 준다. 36.8을 주는 공개 자료는 없다.
- 어댑터 `near_gaze/datasets/vrgaze.py`는 이 쌍을 방위각과 고도로 읽는다(`gaze.from_yaw_pitch(-yaw, pitch)`). GazeShift의 평가 코드도 그렇게 읽는다. 격자는 탄젠트 쌍, 즉 `gaze.from_tangents(-tan(yaw), tan(pitch))`를 가리킨다.
- 두 읽기는 중앙값 0.14°, 최대 2.04°(모서리) 다르다. 부호와 yaw 축은 두 읽기에서 같다. 작업자가 라벨 없이 잰 눈의 회전은 탄젠트 읽기에 더 잘 맞는다.
- 어댑터는 바꾸지 않았다. 바꾸면 캐시와 모든 실험을 다시 만들어야 하고, 모든 VRGaze 수치가 조금씩 바뀐다. 바꿀지는 아직 정하지 않았다.
- 조정자는 캐시의 고정 응시 라벨 7,540쌍에서 탄젠트에 36.8을 곱한 값이 정수와 3×10⁻⁵ 안에서 일치하고(99 백분위), 축마다 절대값이 18개임을 확인했다. 각도에 선형인 격자는 맞지 않는다. 두 읽기의 차이(중앙값 0.143°, 최대 2.043°)도 다시 계산했다.

라벨의 크기도 쟀다. VRGaze 라벨 1°는 눈의 회전 약 0.85°(yaw)와 0.83°(pitch)이고, 이 값은 광선 추적 모델로 측정법의 치우침을 보정한 추론이다. 작업자는 어댑터가 이 배율을 그대로 넘기고, 어느 읽기로도 배율이 없어지지 않는다고 적었다. 라벨을 다시 맞추지 않았다. Nymeria 라벨은 해부학 값의 약 5% 안에 있다.

## 왼쪽 눈 하나의 모습으로 저장한다

- 모든 눈 이미지는 왼쪽 눈처럼 보이도록 저장한다. 오른쪽 눈은 좌우 반전돼 있고, 예측을 라벨과 비교하기 전에 `gaze.mirror`로 되돌린다([report.md](../../report.md#데이터-캐시)).
- 캐시의 `meta.json`은 눈 slot마다 반전 여부(`mirrored`)를 적는다. 양안 캐시는 `(False, True)`, 단안 렌더 캐시는 `(False,)`다.
- 양안 예측은 눈 slot별 예측의 평균을 정규화한 값이다([train-eval](../../reports/phase1/train-eval.md)).
- VRGaze와 Aria Gen 1 모두 눈 카메라가 관자놀이 쪽에 있다. 그래서 Nymeria 영상을 VRGaze에 맞출 때 좌우 반전이 필요 없다([09](../experiments/09-device-transfer.md)).

![VRGaze 캐시의 실제 프레임](../images/vrgaze-frames.jpg)

그림. VRGaze 캐시 `data/cache/vrgaze/r200s2`의 실제 프레임이다. 한 줄이 학습 피험자 한 명이다(id001, id004, id205, id210). 각 줄에는 `label_ok` 프레임 중 yaw가 가장 큰 쌍, 가장 작은 쌍, pitch가 가장 큰 쌍, 가장 작은 쌍, 정면에 가장 가까운 쌍이 왼쪽부터 놓여 있고, 쌍마다 slot 0(왼쪽 눈)과 slot 1(오른쪽 눈, 좌우 반전해 저장)이 나란히 있다. 렌더는 없다. 출처는 Phase 5 작업자가 `montage.py`로 만든 `data/_scratch/device-transfer/vrgaze_montage.png`이고 JPEG로 다시 저장했다. VRGaze 프레임에는 라이선스가 없다.

![Nymeria 캐시의 실제 프레임](../images/nymeria-frames.jpg)

그림. Nymeria 캐시 `data/cache/nymeria/240x320s12`의 실제 프레임이다. 한 줄이 캐시의 첫 참가자 한 명이고 모두 4명이다. 각 줄에는 개인 보정 gaze가 있는 행(`mask_personalized`) 중 yaw가 가장 큰 쌍, 가장 작은 쌍, pitch가 가장 큰 쌍, 가장 작은 쌍, 정면에 가장 가까운 쌍이 왼쪽부터 놓여 있고, 쌍마다 slot 0과 slot 1(좌우 반전해 저장)이 나란히 있다. 렌더는 없다. 출처는 Phase 5 작업자가 `montage.py`로 만든 `data/_scratch/device-transfer/nymeria_montage.png`이고, 폭 1,500 px로 줄여 JPEG로 저장했다. Nymeria는 CC BY-NC 4.0(비상업)이다.

## 캐시 형식

캐시는 샘플 한 개가 한 행인 고정 크기 배열들의 디렉터리다. 정의는 [`near_gaze/cache.py`](../../near_gaze/cache.py)의 docstring에 있다.

| 파일 | 형식 | 내용 |
| --- | --- | --- |
| `images.npy` | uint8 [N, eyes, H, W] | 흑백 영상. 양안 쌍은 eyes=2, 단안은 eyes=1 |
| `gaze.npy` | float32 [N, 3] | 라벨 단위 벡터 |
| `subject.npy`, `session.npy` | int32 [N] | `meta.json`의 피험자와 세션 목록의 번호 |
| `frame.npy` | int64 [N] | 세션 안의 순서 |
| `mask_<name>.npy` | bool [N] | 이름 붙은 부분집합. 예: `mask_static.npy` |
| `extra_<name>.npy` | float32 [N, ...] | 샘플별 추가 값. 예: 렌더의 광축 |
| `meta.json` | | 데이터셋, 라벨 종류(`target`, `model`, `rendered`), 크기, `mirrored`, 피험자, 세션, 데이터셋 자체의 테스트 피험자, 출처 |

`CacheWriter`는 `<path>.tmp`에 쓰고 끝나면 이름을 바꾼다. 중간에 멈춘 실행은 `.tmp`만 남긴다. 분할은 피험자 단위이고, 한 피험자의 샘플은 분할의 한쪽에만 있어야 한다.

## 만든 캐시

| 캐시 | 내용 | 라벨 | 상세 |
| --- | --- | --- | --- |
| `data/cache/vrgaze/r200s2` | 양안 쌍 626,357개, 200×200, 68명. 공식 테스트 7명. 47 GB | 타깃 기반 | [vrgaze 어댑터](../../reports/phase1/vrgaze.md) |
| `data/cache/nymeria/240x320s12` | 양안 쌍 235,045개, 240×320, 236명. 34 GB | 모델 출력. 232명은 개인 보정 gaze | [nymeria 어댑터](../../reports/phase1/nymeria.md) |
| `data/cache/rit-eyes/s-general` | 단안 렌더 48,000장, 200×200, 합성 머리 24개. 1.8 GB | 렌더링 실측 | [rit-eyes 어댑터](../../reports/phase1/rit-eyes.md) |
| `data/cache/swirski/pilot` | 단안 렌더 4,000장, 200×200, 머리 1개 | 렌더링 실측, visual axis | [matched-render-pilot](../../reports/phase2/matched-render-pilot.md) |
| `data/cache/mpfb/h20f200`, `h20f1000`, `h80f50`, `geo_h20f1000` | 단안 렌더, 머리 20개 또는 80개 | 렌더링 실측, visual axis | [mpfb-heads](../../reports/phase2/mpfb-heads.md), [eye-geometry](../../reports/phase2/eye-geometry.md) |

앞의 세 캐시는 조정자가 직접 열어 개수, 피험자 분할, 라벨 값, 좌우 부호를 확인했다. 두 피험자에 걸친 세션은 어느 캐시에도 없다([report.md](../../report.md#데이터-캐시)). Nymeria 어댑터 보고서는 받기 전 계획에서 220,634쌍을 예상했고, report.md는 만든 캐시의 235,045쌍을 적었다. 이 페이지는 report.md를 따른다.

## 마스크와 라벨의 한계

- VRGaze `label_ok`. 세션이 시작되고 20프레임, 라벨이 한 프레임에 1.0° 넘게 움직인 뒤 20프레임이 지나야 참이다. 타깃이 점프한 직후 8~20프레임 동안 눈이 늦는 구간을 걸러낸다. 움직이는 타깃에서 눈이 약 5프레임 늦는 것은 고치지 않았다([report.md](../../report.md#데이터-캐시), [vrgaze 어댑터](../../reports/phase1/vrgaze.md)).
- VRGaze `static`. 논문의 고정 응시 평가 프레임이다. 평가는 `static&label_ok`로 한다.
- VRGaze 데이터에는 두 기록 방식이 섞여 있다. id2xx 피험자 27명은 타깃이 점프하고, 나머지 41명은 타깃이 부드럽게 움직인다. 테스트 7명에는 두 방식이 모두 들어 있다([vrgaze 어댑터](../../reports/phase1/vrgaze.md)).
- RIT-Eyes `mask_glasses`는 안경이 렌더된 프레임, `mask_camera_below`는 카메라가 눈 중심 아래인 프레임이다.
- Nymeria `mask_personalized`는 개인 보정 gaze가 있는 행이다. 없는 행은 일반 gaze로 채운다. Phase 5는 피험자마다 라벨 출처를 하나로 두려고 이 마스크의 행만 썼다([09](../experiments/09-device-transfer.md)).
