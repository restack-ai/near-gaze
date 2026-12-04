# 02. 합성 전용 기준선 (RIT-Eyes S-General)

공개 합성 세트 S-General만으로 학습한 모델은 VRGaze 테스트 피험자에서 16.84 ± 0.34°다. 정면만 찍는 18.63°와 거의 같고, 실제 라벨로 학습한 2.84°와는 14° 차이다.

## 질문

공개된 합성 데이터만으로 학습한 모델이 실제 VRGaze 영상에서 얼마나 맞히는가? 이 값과 지도학습 기준선의 차이가 이후 단계의 개선 폭을 재는 기준이다.

## 설정

- 학습 데이터. RIT-Eyes S-General 렌더 40,000장이다. 캐시 `data/cache/rit-eyes/s-general`은 합성 머리 24개의 단안 렌더 48,000장(200×200)이고, 그중 머리 20개로 학습하고 머리 4개(7, 12, 15, 18)로 에폭을 고른다.
- 평가 데이터. VRGaze 테스트 7명, 두 눈 평균, `label_ok`. 진단 실험은 검증 6명에서만 채점했다.
- 모델과 학습. [01](01-supervised-baseline.md)과 같은 `GazeNet`(ResNet-18, 11,171,779개)이다. 60 에폭, 스텝당 단안 256장(지도학습의 128쌍과 같은 수), weak 증강이다.
- 라벨 규칙. 실제 라벨은 학습에도 에폭 선택에도 쓰지 않았다. 평가 캐시는 마지막 에폭이 끝난 뒤에만 열리고, 라벨이 학습에 닿으면 실패하는 테스트가 있다.
- 실행 전에 정한 것. 설정 파일 6개를 2026-12-02 16:37 KST에 SHA-256으로 고정했고, 16:43에 기대치와 판정 규칙을 적었다. 규칙은 이렇다. 프레임 중앙값이 지도학습의 두 배(약 6°) 이하이고 yaw와 pitch 상관이 0.9 이상이면 S-General을 그대로 쓴다. 공유 선형 사상과 피험자 오프셋을 빼도 두 배를 넘으면 영상의 특징이 옮겨가지 않는 것이다.
- 의존 자산. RIT-Eyes(라이선스 없음)와 VRGaze(라이선스 없음). 연구용 결과다.

![S-General 렌더와 VRGaze 실제 프레임](../images/sgeneral-vs-vrgaze.jpg)

그림. 이 실험의 작업자가 실행 전에 만든 시트다. 위 세 줄은 같은 S-General 렌더 8장을 증강 없이, weak 증강으로, strong 증강으로 보인 것이다. 아래 두 줄은 VRGaze 검증 피험자의 `label_ok` 실제 프레임 8쌍이다. 넷째 줄이 slot 0(왼쪽 눈), 다섯째 줄이 slot 1(오른쪽 눈, 좌우 반전해 저장)이다. 출처는 `data/_scratch/synthetic-baseline/look.png`(`scripts/look.py`)이고 JPEG로 다시 저장했다. RIT-Eyes 렌더와 VRGaze 프레임 모두 라이선스가 없다. 작업자는 이 시트를 이렇게 읽었다. S-General은 가운데 놓인 눈을 정면이나 옆에서 가시광으로 본다. VRGaze는 적외선으로 아래에서 가파르게 올려다보고, 반사점이 고리로 보이고 모서리가 검다.

## 결과

테스트 피험자 7명, 두 눈, `label_ok`. 프레임 중앙값은 [report.md Phase 2 표](../../report.md#phase-2-결과-합성-데이터)에서, E50U50은 [synthetic-baseline](../../reports/phase2/synthetic-baseline.md)에서 가져왔다.

| 학습 데이터 | 프레임 중앙값 (°) | E50U50 (°) | seed | peak VRAM | seed당 학습 시간 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 실제 라벨, 지도학습 ([01](01-supervised-baseline.md)) | 2.84 ± 0.13 | 2.56 ± 0.23 | 3 | 2.79 GiB | 72분 |
| S-General 40,000장 | 16.84 ± 0.34 | 17.60 ± 0.94 | 3 | 3.85 GiB | 10분 |
| 영상 없이 정면만 찍기 | 18.63 | 19.06 | 해당 없음 | 해당 없음 | 해당 없음 |

S-General 안에서 한 가지씩 바꾼 진단 실험이다. 검증 피험자 6명, 두 눈, `label_ok`, seed 3개이고 테스트 피험자는 채점하지 않았다. 출처는 [synthetic-baseline](../../reports/phase2/synthetic-baseline.md)이다.

| 설정 | 바꾼 것 | 프레임 중앙값 (°) | 판정 |
| --- | --- | ---: | --- |
| 기본 | 없음 | 17.12 ± 0.55 | |
| `camera_below` | 카메라가 눈 중심 아래인 프레임만 | 17.36 ± 0.19 | seed 편차 안 |
| `no_glasses` | 안경 없는 프레임만 | 17.19 ± 0.68 | seed 편차 안 |
| `aug_none` | 증강 없음 | 17.38 ± 0.11 | seed 편차 안 |
| `aug_strong` | 강한 증강 | 16.68 ± 0.78 | seed 편차 안 |

시험 시점에 VRGaze 영상을 돌려 카메라 roll을 맞추면 검증 프레임 중앙값이 17.17 ± 0.53°에서 16.54 ± 0.24°로 4% 내려간다(+45° 회전). 작업자가 실행 전에 적은 기준은 4분의 1이었다.

## 의미

출처는 [report.md Phase 2 결과](../../report.md#phase-2-결과-합성-데이터)다.

- 덜 학습된 모델이 아니다. 학습에서 뺀 합성 머리 4개에서는 3.9~4.1°다. 합성과 실제 사이의 격차다.
- 오프셋 문제가 아니다. 피험자별 오프셋을 빼도 15.17°가 남는다. 모델 출력은 실제 yaw의 27%만 따라가고 pitch는 따라가지 않는다.
- S-General 안에서 조건을 바꿔도 달라지지 않는다. 위의 네 진단이 모두 seed 편차 안에 있다.
- VRGaze의 yaw 부호 가정과 맞는다. 합성 모델의 yaw 예측이 실제 라벨과 +0.86의 상관을 보인다.
- 작업자의 판정 규칙으로는 세 번째 경우다. 공유 선형 사상과 피험자 오프셋을 빼도 11.74°라서 영상의 특징이 옮겨가지 않는다.
- 결론. 공개 합성 세트는 Phase 3의 출발점이 못 된다. VRGaze 카메라에 맞춘 렌더가 필요하다. 다음 실험은 [03 카메라를 맞춘 렌더 파일럿](03-matched-render-pilot.md)과 [04 합성 머리 수 곡선](04-head-count.md)이다.

## 확인한 것

- 작업자는 평가 캐시의 라벨만 바꾼 두 학습이 같은 가중치를 내는지 보는 테스트를 붙였고, 하네스를 두 방식으로 고장 내서 테스트가 실패하는 것을 봤다. 진단 설정은 테스트 피험자를 채점하지 못하게 막혀 있다.
- 작업자는 하네스를 바꾼 뒤에도 지도학습 설정이 비트 단위로 같은 결과를 낸다고 적었다. head-count 작업자는 이 비교가 새 하네스를 자기 자신과 비교한 것으로 봤다(추론). head-count 작업자가 Phase 1 하네스 사본과 다시 비교했고, toy 설정에서 비트 단위로 같았다([head-count](../../reports/phase2/head-count.md)).
- report.md에는 이 실험의 수치를 조정자가 다시 계산한 기록이 없다.

## 재실행

```
scripts/download_data.sh rit-eyes
uv run --no-sync python -m near_gaze.datasets.rit_eyes prepare --src data/rit-eyes --out data/cache/rit-eyes/s-general
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/riteyes_synthetic.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/riteyes_synthetic
uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_synthetic
```

진단 실험은 같은 반복문에 `configs/riteyes_camera_below.toml`, `riteyes_no_glasses.toml`, `riteyes_aug_none.toml`, `riteyes_aug_strong.toml`을 넣어 돌린다.

## 보고서와 실행 폴더

- 보고서: [synthetic-baseline](../../reports/phase2/synthetic-baseline.md), [rit-eyes 어댑터](../../reports/phase1/rit-eyes.md), [Phase 0 synthetic-sources](../../reports/phase0/synthetic-sources.md)
- 설정: [`configs/riteyes_synthetic.toml`](../../configs/riteyes_synthetic.toml)
- 실행 폴더: `runs/riteyes_synthetic/`, `runs/riteyes_camera_below/`, `runs/riteyes_no_glasses/`, `runs/riteyes_aug_none/`, `runs/riteyes_aug_strong/` (로컬 링크 `runs` 아래, git에는 없다)
