# 빌드 방법

글꼴 파일과 원본 디스크, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows 기준)

## 준비
- Python 3.11 이상, Pillow, NumPy, SciPy, OpenCV
- 이 저장소를 `작업/work`에 두고 `translation/`을 `trans`라는 이름으로 복사
- `작업/rom/` — 원본 bin 2개와 cue
- `work/fs/` — 디스크 안의 파일(`0`, `1`, `2`, `MOVIE*.CAK` 등)을 꺼내 넣음
- `work/fonts/` — `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri14.ttf`. Noto Sans KR 가변 글꼴은 `C:/Windows/Fonts/NotoSansKR-VF.ttf`를 씁니다.
- 빈 폴더 `work/out/conte`, `work/out/mov`, `work/png`
- (화면 검사용) `work/emu/core/yabause_libretro.dll`

## 순서 (`work`에서 실행)
1. `python tools/ui.py` — 메뉴
2. `python tools/gloss.py` — 용어해설, 경고 화면, 타이틀
3. `python tools/mkconte.py 14 221` — 그림 콘티
4. `python tools/mkmov.py 001 002 … 029` — 동영상 자막 (024 제외)
5. `python tools/build.py ../rom` → 결과 MD5가 README와 같아야 합니다.
6. `xdelta3 -e -0 -S none -f -s "Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Japan) (Track 1).bin" "Kidou Senshi Gundam - Gihren no Yabou - Kouryaku Shireisho (Korean) (Track 1).bin" Gihren_Kouryaku_Shireisho_SS_KO_v1.0.xdelta`

글꼴 판이나 Pillow 판이 다르면 글자 모양이 조금 달라져 MD5가 다를 수 있습니다.

## 검사 도구
`ret.py`·`go.py`(화면 없는 에뮬레이터), `walk.py`·`walk3.py`(전체 화면 순회), `chk.py`(동영상 재생 비교), `uishow.py`(메뉴 그림 펼쳐 보기)
