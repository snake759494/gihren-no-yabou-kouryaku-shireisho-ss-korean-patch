# 기동전사 건담 기렌의 야망 공략지령서 (세가새턴) 비공식 한글패치

세가새턴 일본판 **기동전사 건담 기렌의 야망 공략지령서 (機動戦士ガンダム ギレンの野望 攻略指令書, 반다이 1998)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 번역, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다. 모든 문장은 직접 번역했습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개
전략 시뮬레이션 「기렌의 야망」의 공식 자료 디스크입니다. 본편에서 쓸 수 있는 특별한 세이브 데이터와, 본편에 나온 애니메이션 동영상을 모아 보는 갤러리, 그 동영상을 만들 때 그린 그림 콘티 207쪽, 1년전쟁 용어해설 46항목이 들어 있습니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Japan) (Track 1).bin`**을 준비합니다. 파일명이 달라도 내용이 같으면 됩니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Japan) (Track 1).bin'`
2. xdeltaUI 같은 도구로 원본 Track 1에 `Gihren_Kouryaku_Shireisho_SS_KO_v1.0.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 Track 1, Output File = `Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Korean) (Track 1).bin`)
   - 명령줄: `xdelta3 -d -s "Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Japan) (Track 1).bin" Gihren_Kouryaku_Shireisho_SS_KO_v1.0.xdelta "Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Korean) (Track 1).bin"`
3. Track 2(음악 트랙)는 바뀌지 않으므로 원본 그대로 씁니다. 릴리즈의 `Gihren_Kouryaku_Shireisho_SS_KO_v1.0.cue`를 같은 폴더에 두고 이 파일을 에뮬레이터에서 엽니다. (한글판 Track 1과 원본 Track 2를 가리키는 텍스트 파일입니다)

| 항목 | 값 |
| --- | --- |
| 제품번호 | T-13333G V1.000 (1998-09-06) |
| 원본 Track 1 크기 | 424,646,544 바이트 |
| 원본 Track 1 CRC32 | `2c0cfb0b` |
| 원본 Track 1 MD5 | `038f4904d1deb706aac151283ff1eb7a` |
| 원본 Track 1 SHA-1 | `0e921b1878673d7b8a3fd69bddf9c9fe4373e337` |
| 원본 Track 1 SHA-256 | `d9ce7ae172326a6d8a18f5f9f0fee4a6582d05c7119525ae2cccc0b018148d9c` |
| xdelta 크기 | 90,518,363 바이트 |
| xdelta SHA-256 | `6e38c441befd90aad9b1478cd9440736cef07ae2fe0bf76ddd834dbbed90dc24` |
| 결과 Track 1 크기 | 424,646,544 바이트 |
| 결과 Track 1 MD5 | `2ebd98695c124b01f6fdd4d83573990a` |
| 결과 Track 1 SHA-256 | `488b7ff113ba52ff60320b751ebbf15895ebcf4977bda6dd2d615fdb5dd792fd` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 말고 한글판에서 새로 시작하세요.
- 새턴 실기와 광학드라이브 에뮬레이터(ODE)에서는 동작을 확인하지 않았습니다.
- 이 디스크의 세이브 데이터는 본편 「기렌의 야망」 일본판에서 쓰는 것입니다. 본편과 함께 쓰는 것은 확인하지 않았고, 본편은 이 패치로 한글화되지 않습니다.
- xdelta는 압축하지 않은 형식(`-0`)이라 약 90MB입니다. 대부분은 자막을 넣은 동영상입니다.

## 한글화 내용
- 메인 메뉴와 스페셜 세이브 데이터 15개(숨은 항목 2개 포함)의 이름·설명·저장 화면·안내창
- 명장면 애니메이션 갤러리 목록과 **대사가 있는 동영상 28편의 한글 자막**
- 메이킹 그림 콘티집 **207쪽**: 손글씨 메모와 대사를 지우고 같은 자리에 한글로 넣음
- 용어해설 **46쪽**의 본문과 그림 설명
- 본체 저장 공간 경고 화면 3종
- 타이틀: 원본 로고를 가리지 않게 아래에 작은 한글 자막 「기동전사 건담 기렌의 야망 공략지령서」를 넣음
- 글꼴: **갈무리7·9·11·14**(늘리거나 줄이지 않은 원래 크기), 메뉴와 안내창은 Noto Sans KR 기울임

## 그대로 둔 것
- 타이틀 로고와 저작권 표기, 음성·음악·효과음
- `TURN`, `save`, `WARNING`, `PRESS START BUTTON` 등 원래 영어인 글자
- 대사가 없는 동영상 「솔라 레이 조사」와 「기동 데모」
- 콘티의 `PAN`, `T.B`, 컷 번호 같은 촬영 기호와 그림에 겹친 일부 손글씨

## 검증 범위
yabause 코어를 화면 없이 구동해 확인했습니다. 자동 조작 도구를 함께 썼습니다.
- 메뉴 4개, 세이브 데이터 13개, 동영상 30편, 콘티 207쪽, 용어해설 46쪽을 **게임 안에서 모두 열어** 보았습니다. 전체 내용은 세 번 점검했습니다(그림으로 한 번, 게임 안에서 두 번).
- 동영상 28편은 별도 재생기로도 끝까지 재생해 프레임 수와 소리가 원본과 같은지 확인했습니다.
- 경고 화면 3종과 숨은 세이브 데이터 2개는 메모리 값을 **고쳐서** 띄워 확인했습니다. 저장 실패 안내창은 실제 화면에서 보지 못했습니다.
- 저장 화면에서 빈 칸에 엉뚱한 글자가 잠깐 겹쳐 보이는 현상은 원본도 같습니다(확인에 쓴 에뮬레이터 기준).
- 동영상 자막은 음성 인식으로 받아 적은 대사를 직접 번역한 것이라, 대사를 잘못 알아들은 곳이 있을 수 있습니다.

**실기 동작은 확인하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.png)<br>메인 메뉴 | ![스페셜 세이브 데이터](docs/images/03_save_list.png)<br>스페셜 세이브 데이터 |
| ![세이브 데이터 설명](docs/images/04_save_zeon.png)<br>세이브 데이터 설명 | ![저장 화면](docs/images/14_saving.png)<br>저장 화면 |
| ![명장면 애니메이션 갤러리](docs/images/05_gallery.png)<br>명장면 애니메이션 갤러리 | ![동영상 자막 — 공통 오프닝](docs/images/06_movie_opening.png)<br>동영상 자막 — 공통 오프닝 |
| ![동영상 자막 — 성1호 작전의 개시](docs/images/07_movie_revil.png)<br>동영상 자막 — 성1호 작전의 개시 | ![동영상 자막 — 사기 고양 연설](docs/images/08_movie_a.png)<br>동영상 자막 — 사기 고양 연설 |
| ![동영상 자막 — 사기 고양 연설](docs/images/09_movie_b.png)<br>동영상 자막 — 사기 고양 연설 | ![메이킹 그림 콘티집 목록](docs/images/12_conte_list.png)<br>메이킹 그림 콘티집 목록 |
| ![그림 콘티](docs/images/13_conte.png)<br>그림 콘티 | ![용어해설 — 애너하임 일렉트로닉스사](docs/images/10_glossary_ae.png)<br>용어해설 — 애너하임 일렉트로닉스사 |
| ![용어해설 — 아르테이시아 솜 다이쿤](docs/images/11_glossary_artesia.png)<br>용어해설 — 아르테이시아 솜 다이쿤 | |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 디스크 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
