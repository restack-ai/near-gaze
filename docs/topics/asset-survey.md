# 머리와 눈 자산 조사

머리 여러 개로 렌더링하는 데 쓸 수 있는 자산을 Phase 2에서 조사했다. 머리 자산 15개와 눈 자산 17개다. 약관 없이 받을 수 있고 상업적으로 깨끗한 여러 명분의 자산은 MPFB2와 ICT-FaceKit뿐이고, 머리와 눈을 모두 CC0로 주는 것은 MPFB2 하나다. 프로젝트는 MPFB2로 [05](../experiments/05-mpfb-heads.md)와 [06](../experiments/06-eye-geometry.md)을 렌더했다.

조사하는 동안 어떤 약관에도 동의하지 않았고, 아무것도 구매하지 않았고, 렌더링도 하지 않았다. 출처는 [report.md 머리와 눈 자산 조사](../../report.md#머리와-눈-자산-조사)와 두 슬라이스 보고서 [head-models](../../reports/phase2/head-models.md), [eye-assets](../../reports/phase2/eye-assets.md)다.

## 주요 후보

[report.md](../../report.md#머리와-눈-자산-조사)의 표다.

| 자산 | 지금 받을 수 있는가 | 정체성 | 상업적 사용 / 학습 모델 배포 | 약점 |
| --- | --- | --- | --- | --- |
| MPFB2 (MakeHuman) | 예 | 파라미터 생성. CC0 피부 36종 | 예 / 예. 자산은 CC0이고, 코드의 GPL은 출력에 미치지 않는다 | 눈 주변 피부가 mm당 약 2.6 텍셀이다. 눈꺼풀이 시선을 따라가지 않는다 |
| ICT-FaceKit | 예 | 통계 모델, 정체성 모드 100개 | 예 / 예 (MIT) | 피부 텍스처가 없다 |
| FLAME 2023 Open | 약관 동의 후. MPI 계정 가입 | 통계 모델, 형상 성분 300개 | 예 / 예 (CC BY 4.0) | 텍스처 공간은 비상업이다 |
| 3D Scan Store | 구매. 48개 묶음에 R&D 라이선스 포함 약 1,260파운드 | 묶음당 6~48개 | 사내 R&D는 예 / 불명확 | 렌더로 만든 데이터셋의 배포를 금지한다 |
| UnityEyes 2 | 예 | 스캔한 눈 주변 피부 20종 | 불명확 / 불명확 | 코드는 MIT다. 피부 텍스처는 구매한 스캔에서 나온 것으로 보인다(추론) |

MPFB2의 눈꺼풀은 [05](../experiments/05-mpfb-heads.md)에서 눈의 회전 중심을 따라 돌도록 직접 만들었다.

## 나머지 머리 자산

[head-models](../../reports/phase2/head-models.md)의 요약표에서 가져왔다.

| 자산 | 상업적 사용 / 학습 모델 배포 | 막는 것 |
| --- | --- | --- |
| MB-Lab 1.8.1 (보관됨) | 렌더는 예 / 불명확 | 눈이 몸 메시의 일부다 |
| Human Generator V4 | 상업 라이선스로 예 / 불명확 | 구매 |
| FLAME 2017~2023 학술 버전 | 아니오 / 아니오 | 약관 |
| Basel Face Model 2017, 2019 | 아니오 / 아니오 | 약관 |
| Universal Head Model | 아니오 / 아니오 | 학술 직원 서명 |
| FaceScape | 아니오 / 아니오 | 서명 라이선스, 용량 |
| Headspace, LYHM | 아니오 / 아니오 | 대학 학술 직원 서명 |
| SP-6M (Ten24) | 요약상 예 / 불명확 | 문의와 기업 계약 |
| Reallusion Character Creator 5 | 일반 렌더는 예 / Enterprise 라이선스 없이는 아니오 | 구매, 약관 |
| MetaHuman | 예 / 지금의 FAQ로는 아니오 | Epic 계정과 EULA |
| Daz Genesis 9 | 렌더는 예 / 불명확 | Daz 계정 |
| Microsoft Rocketbox | 예 / 예 (MIT) | 없음. 눈이 별도 기하가 아니다 |

## 눈과 근적외선 자산

[eye-assets](../../reports/phase2/eye-assets.md)의 요약표에서 가져왔다.

| 자산 | 상업적 사용 / 학습 모델 배포 | 비고 |
| --- | --- | --- |
| MakeHuman / MPFB2 눈, 속눈썹, 피부 | 예 / 예 | CC0. 각막 층이 있는 두 겹 눈 |
| UnityEyes 2 | 불명확 / 불명확 | MIT 코드. 피부 텍스처의 권리가 불명확하다 |
| U2Eyes, SynthesEyes, LEyes | 아니오 / 불명확 | CC BY-NC-SA 4.0 |
| Blender Human Base Meshes 눈 | 예 / 예 | CC0(2차 출처). 기하만 있다 |
| CASIA-IrisV4, ND-IRIS-0405, PolyU | 아니오 / 불명확 | 실제 근적외선 홍채. 연구용 한정, 신청 필요 |
| NIST 피부 반사율 자료 | 예 / 예 | 100명의 스펙트럼 |
| Lin 외 2025, GazePrior | 해당 없음 | 공개되지 않았다 |

## 발견한 것

출처는 [report.md](../../report.md#머리와-눈-자산-조사)다.

- SynthesEyes, NVGaze, RIT-Eyes는 모두 3D Scan Store의 유료 스캔을 썼다.
- Reallusion과 MetaHuman은 AI 학습 용도를 막는다. BFM, FaceScape, Headspace, UHM은 비상업이다.
- 상업적으로 쓸 수 있는 근적외선 홍채 텍스처는 찾지 못했다. CASIA, ND-IRIS-0405, PolyU는 연구용 한정이고 신청이 필요하다.
- 850~940 nm에서는 홍채 색 차이가 거의 사라지고 구조가 남는다. 피부 밝기 차이도 줄어든다. NIST의 100명 스펙트럼에서 가장 밝은 피부와 가장 어두운 피부의 비가 550 nm에서 3.66배, 850 nm에서 1.36배다.
- Meta의 근적외선 눈 스캔(195명)과 GazePrior의 데이터는 공개되지 않았다.
- Phase 0은 UnityEyes에 라이선스가 없다고 적었다. UnityEyes 2 저장소에는 원작자가 2018년에 커밋한 MIT 라이선스가 있다. 이것이 2016년 다운로드에도 적용되는지는 불명확하다(추론)([eye-assets](../../reports/phase2/eye-assets.md)).

## 확인한 것

- 조정자는 두 보고서가 `python3 scripts/check_phase0.py`를 통과하는 것을 확인했다. 인용문은 174개다.
- 조정자는 MPFB2, ICT-FaceKit, UnityEyes 2의 라이선스 문구를 원본에서 직접 받아 대조했다. 나머지 값은 작업자가 가져온 것이다([report.md](../../report.md#머리와-눈-자산-조사)).

## 열린 질문

출처는 두 슬라이스 보고서의 Open questions다.

- Epic이 MetaHuman의 AI 학습 금지를 없앴는가? 가져온 FAQ는 여전히 금지한다. 2차 출처는 Epic의 계획을 전하지만, Epic의 변경 기록은 스크립트로 읽을 수 없었다.
- Ten24는 3D Scan Store나 SP-6M 렌더로 학습한 gaze 모델의 배포를 허락하는가? 약관은 학습 세트의 배포를 막고, 모델은 다루지 않는다.
- UnityEyes 피부 텍스처에 원작자의 MIT 허락이 미치는가?
- 상업적 권리가 있는 무료 근적외선 홍채 텍스처가 있는가? 찾지 못했다.
- MPFB의 형상 파일(`.target.gz`)에는 파일별 CC0 표기가 없다. 저장소의 `LICENSE.md`가 CC0로 명시한다([mpfb-heads](../../reports/phase2/mpfb-heads.md)).
