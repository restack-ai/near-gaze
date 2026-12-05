# 10. VRGaze 라벨의 크기

VRGaze 라벨 1°는 눈의 회전 약 0.85°(yaw)와 0.83°(pitch)다. 라벨이 눈의 회전을 크게 적는다. 이 차이는 렌더로 학습한 모델의 좁은 출력 폭 중 yaw 격차의 6분의 1쯤만 설명하고, 나머지는 영상의 차이다.

## 질문

프로젝트의 진단은 모두 출력 폭(gain)에 기댄다. 출력 폭은 VRGaze에서 라벨이 1° 움직일 때 모델 출력이 움직이는 각도다. 라벨 1°가 눈의 회전 1°보다 크다면 완벽한 모델의 출력 폭도 1보다 작고, 지금까지의 결과를 틀린 기준으로 읽은 것이 된다. VRGaze 라벨 1°는 눈의 회전 1°인가? 아니라면 축마다 얼마인가?

두 결과가 이 질문을 낳았다. [06](06-eye-geometry.md)에서 실제 VRGaze 동공은 라벨 1°당 해부학적 눈의 0.74~0.85배만 움직였다. [09](09-device-transfer.md)에서 Nymeria로 학습한 모델은 VRGaze 라벨의 yaw 0.58배, pitch 0.44배만 따라갔다. 둘 다 라벨 크기의 차이를 증명하지는 못한다. 두 기기의 영상 차이도 출력 폭을 낮출 수 있다. 이것은 조정자의 가설이었고, 작업자는 가설을 가정하지 말고 시험하라는 지시를 받았다([kickoff](../../reports/followup/label-scale-kickoff.md)). 브리프의 Phase 0부터 5까지가 끝난 뒤에 운영자가 고른 시험이다([report.md 후속 시험](../../report.md#후속-시험)).

## 설정

- 회전 측정. 동공의 영상 타원에서 원의 법선을 정확한 원근 투영으로 구하고(Safaee-Rad 외 1992), 각막 굴절을 Mathur 외 2013의 측정으로 되돌린다(E = 1.12). 이 단계에는 라벨이 들어가지 않는다. 라벨은 마지막 회귀에만 들어간다. 눈-세션마다 회전 하나를 자유롭게 두고 축별 배율을 맞춘다.
- 데이터. VRGaze는 학습 피험자 55명의 고정 응시 프레임이다(눈-세션 603개, 24,269프레임). Nymeria는 Phase 5 분할의 학습 참가자 중 162명의 개인 보정 행이고, 눈마다 자기 시선 라벨을 쓴다(눈-세션 315개, 28,066프레임). 테스트 피험자 7명은 읽지도 채점하지도 않았다.
- 카메라. VRGaze는 Phase 2의 라벨 없는 카메라 맞춤(초점 거리 332 px), Nymeria는 시퀀스마다 공장 보정 값을 쓴다.
- 측정법 자체의 치우침. Le Grand 모식 눈을 각 데이터셋의 카메라 기하에서 광선 추적해, 이 측정법이 참값 1을 얼마로 읽는지 쟀다. 모델에서 나온 추론이다.
- 함께 본 것. Phase 5가 저장한 예측에서 두 방향 전이의 출력 폭을 검증 쪽에서 다시 쟀다. VRGaze가 화면의 타깃을 각도로 바꾸는 방식을 논문, 데이터 카드, GazeShift 코드에서 찾고, 어댑터 `near_gaze/datasets/vrgaze.py`와 대조했다.
- 실행 전에 정한 것. 2026-12-05 08:55 KST, 출력 폭을 하나도 계산하기 전에 결과별 의미와 판정 규칙을 적고 SHA-256을 남겼다. "VRGaze 라벨이 크게 적는다"는 세 조건을 모두 만족할 때다. VRGaze의 라벨 1°당 회전이 두 축 모두 0.90 이하여야 한다. VRGaze 대 Nymeria 비가 0.90 이하이고 bootstrap 95% 구간이 0.95 아래여야 한다. 초점 거리 ±10%와 굴절 보정을 바꿔도 그 구간이 0.95 아래여야 한다. 비가 두 축 모두 0.93~1.07이면 "차이 없음"이다. 두 데이터셋의 값이 모두 0.90 이하이고 비가 0.93~1.07이면 라벨이 아니라 측정법의 문제로 본다. 나머지는 "판정 안 됨"이다.
- 계산. GPU를 쓰지 않았고 저장소의 코드와 설정을 바꾸지 않았다.
- 의존 자산. VRGaze 프레임이나 라벨에서 나온 모든 수치는 VRGaze(라이선스 없음)에 의존한다. Nymeria 수치는 Nymeria(CC BY-NC 4.0, 라벨은 Meta 모델의 출력)에도 의존한다. 아래 출력 폭 표의 RIT-Eyes 행은 RIT-Eyes(라이선스 없음)에 의존한다.

![피험자별 라벨 1°당 회전](../images/label-scale-k.png)

그림. 라벨 1°당 눈의 회전을 피험자마다 한 점으로 그렸다. 회전은 동공의 영상 타원에서 라벨 없이 쟀다. 위에서부터 VRGaze 학습 피험자 55명의 yaw, Nymeria 학습 참가자 162명의 yaw, VRGaze의 pitch, Nymeria의 pitch이고, 검은 세로선은 평균이다. 회색 띠는 그 데이터셋의 카메라에서 본 광선 추적 모델 눈이 참값 1을 읽는 값(낮은 끝)부터, 같은 값을 Mathur 외가 잰 각막 평탄화에 맞춘 값(높은 끝)까지다. 초록 선은 라벨과 회전이 같은 경우인 1이다. 출처는 label-scale 작업자가 그린 [`reports/followup/label-scale-k.png`](../../reports/followup/label-scale-k.png)이고 그대로 복사했다. 영상 프레임은 없다. 수치는 VRGaze(라이선스 없음)와 Nymeria(CC BY-NC 4.0)에 의존한다. 조정자는 이 그림을 직접 봤다.

## 결과

라벨 1°당 회전, 피험자 평균과 피험자 bootstrap 95% 구간이다. 출처는 [report.md VRGaze 라벨의 크기](../../report.md#vrgaze-라벨의-크기)이고, 비의 행은 [label-scale](../../reports/followup/label-scale.md)에서 가져왔다.

| 데이터 | 피험자 | yaw [95% 구간] | pitch [95% 구간] |
| --- | ---: | --- | --- |
| VRGaze 학습 피험자 | 55 | 0.822 [0.805, 0.838] | 0.797 [0.781, 0.813] |
| Nymeria 학습 참가자 | 162 | 0.884 [0.868, 0.901] | 0.925 [0.909, 0.941] |
| 비, VRGaze / Nymeria | | 0.930 [0.905, 0.954] | 0.862 [0.839, 0.885] |

측정법의 치우침과 VRGaze 초점 거리의 범위를 반영한 추정이다. 측정값과 광선 추적에서 끌어낸 추론이다. 출처는 [label-scale](../../reports/followup/label-scale.md)의 Best estimates다.

| | VRGaze yaw | VRGaze pitch | Nymeria yaw | Nymeria pitch |
| --- | --- | --- | --- | --- |
| 라벨 1°당 회전, 추정(추론) | 0.85 (0.80~0.90) | 0.83 (0.78~0.89) | 0.93 (0.89~0.97) | 0.97 (0.93~1.01) |

Phase 5 모델의 두 방향 출력 폭, 검증 쪽, seed 3개의 평균 ± 표준편차다. VRGaze 쪽은 검증 6명의 `label_ok` 48,302쌍, Nymeria 쪽은 검증 20명의 개인 보정 행 18,020쌍이다. 출처는 [label-scale](../../reports/followup/label-scale.md)이다.

| | yaw | pitch |
| --- | --- | --- |
| Nymeria 모델을 VRGaze에 적용 | 0.532 ± 0.018 | 0.388 ± 0.056 |
| VRGaze 모델을 Nymeria에 적용 | 0.376 ± 0.012 | 0.295 ± 0.039 |
| 두 값의 곱 | 0.200 ± 0.006 | 0.114 ± 0.019 |

각 기기 안에서의 곱은 yaw 0.906, pitch 0.898이다. 두 방향의 곱은 그 0.22배와 0.13배다.

주요 모델의 출력 폭을 라벨 기준과 회전 기준으로 읽은 값이다. VRGaze 검증 6명, `label_ok`, 두 눈이다. 회전 기준은 라벨 기준을 0.85(yaw)와 0.83(pitch)으로 나눈 값이고, 괄호는 추정 범위의 양 끝으로 나눈 값이다. 보고된 오차는 하나도 바꾸지 않는 진단이다. 출처는 [label-scale](../../reports/followup/label-scale.md)의 5절이고, 행 일부만 옮겼다.

| 모델 | seed | yaw, 라벨 기준 | pitch, 라벨 기준 | yaw, 회전 기준 | pitch, 회전 기준 |
| --- | ---: | ---: | ---: | --- | --- |
| Phase 2 파일럿: Swirski 머리 1개, 3,200장 | 3 | 0.36 ± 0.02 | 0.23 ± 0.02 | 0.42 (0.40~0.45) | 0.28 (0.26~0.29) |
| MPFB 머리 16개, 16,000장 | 3 | 0.37 ± 0.01 | 0.17 ± 0.01 | 0.44 (0.41~0.46) | 0.20 (0.19~0.22) |
| MPFB 해부학 눈, 16,000장 | 3 | 0.35 ± 0.02 | 0.15 ± 0.05 | 0.41 (0.39~0.44) | 0.18 (0.17~0.19) |
| RIT-Eyes S-General | 3 | 0.20 ± 0.00 | 0.01 ± 0.07 | 0.24 (0.22~0.25) | 0.01 |
| DINOv2 ViT-B (b) 합성 미세조정 | 3 | 0.45 ± 0.03 | 0.23 ± 0.03 | 0.53 (0.50~0.56) | 0.28 (0.26~0.30) |
| DINOv2 ViT-B (c) 합성과 라벨 없는 실제 영상 | 3 | 0.31 ± 0.08 | 0.21 ± 0.02 | 0.37 (0.35~0.39) | 0.26 (0.24~0.27) |
| Phase 4 student, ViT-B (c)에서 증류 | 3 | 0.30 ± 0.08 | 0.20 ± 0.02 | 0.35 (0.33~0.37) | 0.24 (0.23~0.26) |
| Phase 5 Nymeria 모델, 적응 없음 | 3 | 0.53 ± 0.02 | 0.39 ± 0.06 | 0.63 (0.59~0.66) | 0.47 (0.44~0.50) |
| 참조: DINOv2 ViT-S, 실제 VRGaze 라벨로 학습 | 3 | 0.94 ± 0.00 | 0.93 ± 0.01 | 1.11 (1.05~1.18) | 1.12 (1.06~1.19) |

렌더와 teacher는 렌더된 눈의 자세, 즉 회전 각도를 배운다. 그래서 완벽한 모델이라면 라벨 기준 열에서 0.85와 0.83, 회전 기준 열에서 1을 보인다. 참조 행은 VRGaze 라벨을 배우므로 회전 기준 열에서 1을 넘는 것이 맞다. 이 표의 값은 검증 쪽이다. report.md의 Phase 3 출력 폭은 테스트 쪽이다.

## 의미

출처는 [report.md VRGaze 라벨의 크기](../../report.md#vrgaze-라벨의-크기)와 [label-scale](../../reports/followup/label-scale.md)이다.

- VRGaze 라벨은 눈의 회전을 크게 적는다. 측정법 자체의 치우침을 보정한 추정으로 라벨 1°가 yaw 회전 0.85°, pitch 회전 0.83°다. 치우침의 범위는 각막 모델을 광선 추적해서 정했으므로 이 추정은 모델에서 나온 추론이다.
- 실행 전에 적어 둔 규칙으로는 pitch만 "크게 적는다"를 통과한다. yaw는 Nymeria와의 비(0.93)가 기준(0.90)에 못 미쳐 판정이 나지 않았다. yaw의 결론은 절대값과 치우침 범위에 기댄다. 작업자는 yaw도 크게 적힌다고 읽었고, pitch보다 덜 확실하다고 적었다.
- Nymeria 라벨은 해부학 값의 약 5% 안에 있다. 벗어나는 쪽은 VRGaze다.
- 완벽하게 회전을 읽는 모델도 VRGaze에서 출력 폭이 yaw 0.85, pitch 0.83쯤이다. 1이 아니다. 작업자는 이 값이 [06](06-eye-geometry.md)의 0.74~0.85보다 나은 상한이라고 적었다. 회전 중심의 위치에 기대지 않기 때문이다.
- 이 차이는 합성 모델의 좁은 출력 폭을 조금만 설명한다. 맞춤 렌더로 학습한 모델은 라벨 기준 0.35~0.39, 회전 기준 0.41~0.46이다. yaw 격차의 6분의 1쯤이고, 나머지는 영상의 차이다.
- Phase 5의 좁은 출력 폭도 라벨 크기 때문이 아니다. 두 방향 출력 폭의 곱이 yaw 0.20, pitch 0.11이다. 라벨 크기만 다르다면 1에 가까워야 한다. [09](09-device-transfer.md)의 0.58과 0.44는 테스트 쪽 값이고, 검증 쪽은 0.53과 0.39다.
- VRGaze의 고정 타깃 라벨은 축마다 atan(k / 36.8)에 놓이고, k는 -17부터 17까지의 정수다. 평면 위 격자를 두 개의 탄젠트로 읽은 값이다. 논문은 "헤드셋의 알려진 기하"로 변환했다고만 적는다. 36.8을 주는 공개 자료는 없다.
- 어댑터는 이 쌍을 방위각과 고도로 읽는다. GazeShift의 평가 코드도 그렇게 읽는다. 두 읽기는 중앙값 0.14°, 최대 2.04°(모서리) 다르다. 어댑터는 바꾸지 않았다. 바꾸면 캐시와 모든 실험을 다시 만들어야 한다. 자세한 내용은 [gaze 좌표계와 캐시 형식](../topics/gaze-and-cache.md#vrgaze-라벨은-탄젠트-격자-위에-있다)에 있다.
- 왜 VRGaze 라벨이 크게 적히는지는 가리지 못했다. 작업자는 변환이 타깃 평면을 36.8 격자 간격에 두었는데 광학상으로는 약 43에 있다면 0.85가 나온다고 적었다. 43이라는 값의 근거는 없는 산술이고 추론이다. 저자에게 묻는 것은 실행 밖의 연락이라 운영자가 정할 일이다.
- 아무것도 다시 맞추지 않았고, 보고된 오차는 그대로다. 작업자는 VRGaze 라벨을 다시 맞춰도 보정 뒤 수치는 바뀌지 않는다고 적었다. 사용자별 affine 보정이 배율을 흡수하기 때문이다. 다만 회전 각도로 학습한 모델의 보정 없는 VRGaze 수치는 모두 바뀐다.

## 확인한 것

- 조정자는 캐시의 고정 응시 라벨 7,540쌍에서 탄젠트에 36.8을 곱한 값이 정수와 3×10⁻⁵ 안에서 일치하고(99 백분위), 축마다 절대값이 18개임을 확인했다. 각도에 선형인 격자는 맞지 않는다. 두 읽기의 차이(중앙값 0.143°, 최대 2.043°)도 다시 계산했다. 피험자별 값의 그림을 직접 봤다. 회전 측정과 치우침 범위는 작업자의 측정이고 다시 재지 않았다([report.md](../../report.md#vrgaze-라벨의-크기)).
- 작업자는 측정법을 합성 데이터로 점검했다. 무작위 원 500개의 법선을 최악 1.2e-6° 안에서 되찾는다. 알려진 배율로 도는 눈을 VRGaze 카메라로 본 합성 동공에서 참값 1을 0.999로, 0.8을 0.800으로 읽는다. 굴절 보정을 빼면 0.8을 0.71로 읽는다.
- 작업자는 변형에 대한 민감도를 쟀다. VRGaze 초점 거리를 ±10% 바꾸면 VRGaze 값이 -4%와 +3% 움직이고, 라벨 크기와 상관없는 맞춤 잔차는 1.025배에서 가장 작다. VRGaze 해상도를 절반으로 줄이면 1.7%(yaw)와 1.9%(pitch) 낮아진다. VRGaze의 두 기록 방식은 yaw 0.81 대 0.83, pitch 0.79 대 0.80으로 같다.
- 작업자의 출력 폭 스크립트는 저장된 예측에서 다시 계산한 출력 폭이 각 실행의 기록과 1e-6 안에서 같은지, 채점한 행에 테스트 피험자가 없는지 assert로 확인한다. 모든 실행이 통과했다.
- 판정 규칙은 출력 폭을 계산하기 전에 적었고, 원본 사본과 SHA-256이 `data/_scratch/label-scale/prewritten_0855.md`에 있다.
- 저장소 코드를 바꾸지 않았다. `uv run --no-sync pytest -q`가 141개 통과했다.

## 재실행

모든 명령은 저장소 루트에서 CPU로 돈다. 스크립트는 `data/_scratch/label-scale/`에 있고 git에는 없다.

```
S=data/_scratch/label-scale
PYTHONPATH=. uv run --no-sync python $S/cross_gains.py runs/transfer_source runs/transfer_reverse_none runs/transfer_check_baseline > $S/cross_gains_main.jsonl
PYTHONPATH=. uv run --no-sync python $S/read_vrgaze.py
PYTHONPATH=$S uv run --no-sync python $S/fit_vrgaze.py 1.0
/data/near-gaze/venv-aria/bin/python -I $S/aria_calib_all.py data/nymeria/sequences $S/aria_calib.json
PYTHONPATH=.:$S uv run --no-sync python $S/fit_nymeria.py
PYTHONPATH=.:$S uv run --no-sync python $S/vr_sessions.py 1.0 1.12 angle
PYTHONPATH=.:$S uv run --no-sync python $S/nym_sessions.py 1.12 15
PYTHONPATH=.:$S uv run --no-sync python $S/ratio.py
PYTHONPATH=.:$S uv run --no-sync python $S/gains_table.py 0.85 0.83
```

초점 거리와 굴절 변형, 광선 추적, 점검, 그림 명령은 [label-scale](../../reports/followup/label-scale.md)의 How to run it에 있다.

## 보고서와 실행 폴더

- 보고서: [label-scale](../../reports/followup/label-scale.md), [kickoff](../../reports/followup/label-scale-kickoff.md)
- 그림: [`reports/followup/label-scale-k.png`](../../reports/followup/label-scale-k.png)(피험자별 값), [`reports/followup/label-scale-fits.jpg`](../../reports/followup/label-scale-fits.jpg)(VRGaze와 Nymeria 프레임에 맞춘 동공 타원)
- 읽은 실행 폴더: `runs/transfer_source/`, `runs/transfer_reverse_none/`, `runs/transfer_check_baseline/`, 그리고 출력 폭 표의 Phase 2~5 실행 폴더 (로컬 링크 `runs` 아래, git에는 없다)
- 스크립트와 중간 파일: `data/_scratch/label-scale/` (로컬 링크 `data` 아래, git에는 없다)
