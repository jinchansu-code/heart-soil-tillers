# 마음밭 갈기 · 전인적 소그룹 온라인 교재

휴대폰과 PC에서 읽고, 답과 메모를 적고, 마친 부분을 표시할 수 있는 웹 교재입니다.

- 참가자 책자 (카톡으로 보내는 주소): https://jinchansu-code.github.io/heart-soil-tillers/
- 인도자용 (4주 회기별 안내 · 모임 진행 타이머): https://jinchansu-code.github.io/heart-soil-tillers/leader/
- 12주 리더 과정 (기경자 노트 · 과정 운영 안내): https://jinchansu-code.github.io/heart-soil-tillers/course12/

적은 답·체크·메모는 각자 기기의 브라우저에만 저장됩니다. 다른 기기로 옮길 때는 '내 기록'의 백업 코드를 쓰세요.

다시 만들기: `tools/parse.py` (docx → json) → `tools/build.py` → `tools/render2.py` + `tools/tpl2.html`

원본(2026-12 개정판 docx 네 개)을 `/tmp/build/`에 참가자책자·기경자노트·인도자안내·12주과정_운영안내 `.json`으로 바꾼 뒤 위 순서로 만듭니다. 단원 id, 탭 순서, 쓰는 칸 번호(`build.py`의 `IDS`)를 바꾸면 이미 저장된 답이 어긋납니다.
