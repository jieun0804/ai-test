# 현행 판으로 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「다 올렸다」고 볼 조건과, 고쳐도 되는 파일의 목록이다. 기능 중심 테스트(`TEST/`)가 「유지할 기능」 표를 검사한다.
- 요청서: `notes/request.md`(목표 · 유지할 기능 8줄) · 지킬 기능 자세한 목록: `notes/keep.md`(F1~F24 · A1~A9) · 문제 기록: `notes/problems.md`(P1~P13)
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다(원본 가상환경 `.venv` — Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10, 예제 데이터 `bakerydemo/base/fixtures/bakerydemo.json`). 업무 규칙으로 계산한 값이 아니다. 원본의 출력이 이상해 보여도 그대로 정답으로 두고, 바꿀지는 사람이 정한다.
- 표의 번호(F4 · A9 …)는 「기능 한 줄(`notes/keep.md`) → 테스트(`test_f4_…`) → 테스트 출력의 그 줄」을 잇는 고리다. 사람은 기능 이름으로 읽는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 | 올리기 전(지금) | Claude 초안, 사람이 읽고 받는다 |
| 변경 범위 | 올리기 전 초안 → 원인 분석(`/analyze-cause`)에서 확정 | Claude(사람이 읽고 판단) |
| 완료 기준의 「결과」 칸 | 올린 뒤 | Claude(명령 출력에서 옮긴다) · 화면 확인은 사람 |

## 목표

| 구성 | 지금(2022년 원본) | 목표 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10 | 6 |
| Wagtail | 2.16.3 | 8.1 |

- 목표 판으로 **한 번에** 올린다(CLAUDE.md 「공통 규칙」). 유저 화면(`/`)과 외부 연동 API(`/api/v2/`)의 출력은 원본과 같게 둔다. 관리 화면(`/admin/`)은 범위 밖이다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 커밋과 태그는 사람이 한다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

요청서의 「유지할 기능」 8줄과, 그것을 지키는 `notes/keep.md`의 기능 · 테스트 · 원본 출력이다. 기능별 테스트 35개는 원본(`.venv`)에서 모두 통과한다(2026-12-09). 여기에 원본 출력 파일과 견주는 x1~x6(`TEST/test_expected.py` ↔ `tests/expected/*.json`)과, keep.md 한 줄 = 테스트 하나인 35개(`TEST/test_keep.py` ↔ `tests/expected/keep.json`, 원본 버그도 지킨다)를 더해 76개다.

| 요청서 줄 | keep 번호 | 테스트 (`TEST/`) | 2022년 원본의 출력(기대값 요약) |
|---|---|---|---|
| 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | F2 · F3 | `test_screens.HomeTests.test_f2_…` · `MenuTests.test_f3_…` | 위 메뉴 Breads · Locations · Blog · Gallery · Contact Us · About (이 순서, 6개 화면 모두) · 홈에서 빵 4 · 매장 3 · 글 6 링크 |
| 메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 ★ | F4 | `MenuTests.test_f4_…`(버튼 · 메뉴 요소가 있는지까지) + **사람이 확인** | 폭 768px 미만에서 오른쪽 위 ☰ → 눌러 펼침 · 다시 눌러 접힘. 768px 이상은 ☰ 없음 |
| 블로그: 글 목록의 순서가 그대로다 ★ | F12 | `BlogTests.test_f12_…` | Icelandic(Mar 21) → Desserts → Bread and Circuses → Joy of Soda(글쓴이 둘) → Sliced Bread → Wild Yeast(Jan 12) |
| 블로그: 태그를 누르면 그 태그의 글만 남는다 ★ | F13 (· F14) | `BlogTests.test_f13_…` · `test_f14_…` | `yeast` → 3개 · `fire` → 1개 · `baking` → 1개, 그 밖의 글은 없음 · 없는 태그 → `/blog/`로 안내 글 |
| 빵: 빵마다 원산지와 종류가 보인다 | F6 | `BreadTests.test_f6_…` | Bolani → Afghanistan · Flatbread 등 4장 |
| 매장: 영업시간과 영업 상태 문구가 보인다 ★ | F10 · F11 | `LocationTests.test_f10_…` · `test_f11_…` | Akranes 월 9 a.m.–6 p.m. … 일 Closed · 월 10:00 「This location is currently open」 · 월 20:00 · 일 12:00 「Sorry, this location is currently closed」 |
| 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 ★ | F19 (· F20 · F21) | `test_search.SearchTests` 3개 | `bread` → 빵 2 · 글 4 · `reykjavik` → 매장 1 · `icelandic` → 글 1 · 없는 낱말 → 「No results found」 |
| 문의: 문의를 보내면 감사 화면이 뜬다 ★ | F23 (· F22 · F24) | `test_contact.ContactTests` 3개 | 「Thanks! We've received your message …」 · 메일 1통 · 필수 칸이 빠지면 폼 다시 · 메일 0통 |
| 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 ★ | A1 · A2 · A3 · A7 · A9 (· A4 · A5 · A6) | `test_api.PagesApiTests` · `ApiShapeTests` | total_count 30 · id 34 Anadama의 type · slug · html_url · first_published_at · 키 집합(목록 · 상세 · 그림) 그대로 |
| 데이터: DB의 페이지와 이미지가 그대로다 | 9절 · A1 · A8 | `test_api.PagesApiTests.test_a1_…` · `ImagesApiTests.test_a8_…` | 페이지 30 · 그림 37 |

- 요청서에 없지만 함께 지키는 원본 기능: F1 · F5 · F7 · F8 · F9 · F15~F18 · A8(`notes/keep.md` 10절).
- 테스트로 못 지키는 것(**사람이 확인**): ☰가 실제로 펼쳐지고 접히는 것, 아이콘 다섯 곳(검색창 돋보기 · 홈 화살표 · 빵부스러기 집 · 푸터 GitHub · Twitter)의 모양. 방법은 `notes/keep.md` 「사람이 확인하는 법」.

## 완료 기준 — 아래가 모두 참이면 「됐다」

「결과」 칸은 올린 뒤 명령 출력에서 옮긴다. `<새 Python>` = 목표 판을 깐 가상환경의 Python(아직 정하지 않았다 — 아래 「정할 것」).

| # | 완료 기준 | 확인 명령 · 방법 | 통과 조건 | 결과 |
|---|---|---|---|---|
| C1 | 목표 판으로 돈다 | `<새 Python> --version` · `<새 Python> -m pip list` | Python 3.12.x · Wagtail 8.1.x · Django 6.x | |
| C2 | 유지할 기능이 그대로다(올린 판) | `<새 Python> manage.py test` | `Ran 76 tests` · `OK` (failures · errors · skipped 모두 0, 테스트 수가 기준점과 같다) | |
| C3 | 원본도 여전히 같은 테스트를 통과한다(테스트가 원본 기준임을 보증) | `.\.venv\Scripts\python.exe manage.py test` | `Ran 76 tests` · `OK` | |
| C4 | 테스트와 기대값을 고치지 않았다 | `git diff baseline-3 -- TEST tests notes/keep.md notes/request.md` | 출력 없음 | |
| C5 | 설정 · 모델에 남은 문제가 없다 | `<새 Python> manage.py check` · `<새 Python> manage.py makemigrations --check --dry-run` | 「no issues」 · 「No changes detected」 | |
| C6 | 고칠 파일 밖이 바뀌지 않았다 | `git diff baseline-3 --stat` | 아래 「변경 범위」의 고칠 파일만 보인다 | |
| C7 | 화면이 원본과 같다(사람) | 원본과 올린 판을 같은 크기로 캡처해 견준다(`notes/keep.md` 「사람이 확인하는 법」) · ☰ 펼침 · 접힘 · 아이콘 다섯 곳 | 사람이 「같다」고 확인 | |
| C8 | 실제 DB의 데이터가 그대로다 | 작업본 DB를 올린 판으로 `migrate`한 뒤 `/api/v2/pages/` · `/api/v2/images/`의 total_count | 30 · 37 (원본과 같다) | |
| C9 | 기준점과 올린 결과가 커밋되어 있다(사람) | `git log --oneline` · `git status --short` | 기준점 커밋(태그 `baseline-3`) 뒤에 올린 결과 커밋, 작업 트리 깨끗 | |

## 변경 범위 — 고칠 파일과 고치지 않을 파일

**초안이다.** `notes/problems.md`에서 사람이 고른 문제에 따라 `/analyze-cause`가 확정한다. 근거는 `notes/gap.md` 1절(B#)과 `git grep`(2026-12-09).

### 고칠 파일 (후보)

| 파일 | 왜 (문제 번호) |
|---|---|
| `requirements/base.txt` | 판 고정(P1 · P5 · P8) — CLAUDE.md 「폴더」대로 **고칠 때 묻는다** |
| `bakerydemo/settings/base.py` | `'wagtail.core'` · `modeladmin` · `wagtailfontawesome` · `debug_toolbar` 앱 · 미들웨어(P2 · P4 · P5 · P8) |
| `bakerydemo/urls.py` | `wagtail.core` urls · `debug_toolbar`(P2 · P8) |
| `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | `wagtail.core` · 편집 패널 옛 이름 · StreamField(P2 · P3 · P9) |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` | `wagtail.core`(P2) |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin`(P4) — 서버가 뜨게 하는 데까지만, 관리 화면 동작은 바꾸지 않는다 |
| `bakerydemo/search/views.py` | `wagtail.core` · `Query` 이동(P2 · P6) |
| `bakerydemo/templates/includes/head.html` | `{% fontawesome_css %}`(P5) |
| 마이그레이션 8개: `bakerydemo/base/migrations/0001_initial.py` · `0002_auto_20170329_0055.py` · `bakerydemo/blog/migrations/0001_initial.py` · `0003_auto_20170329_0055.py` · `bakerydemo/breads/migrations/0001_initial.py` · `0003_auto_20170329_0055.py` · `bakerydemo/locations/migrations/0001_initial.py` · `0003_auto_20170329_0055.py` | `wagtail.core` import(P2) |
| 새 마이그레이션 파일(`bakerydemo/*/migrations/00NN_*.py`) | StreamField 저장 방식 등 새 판이 요구하는 것(P9 — 추측) |
| `bakerydemo/base/fixtures/bakerydemo.json` | **이미 바꿨다**(`wagtailsearch` 6건 삭제, 사람이 그대로 두기로 함 — `notes/gap.md` D1). `grouppagepermission`도 막히면 여기(P7 — 추측) |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `TEST/**` · `tests/expected/**` | 테스트와 기대값 — 실패해도 그대로 두고 멈춘다(CLAUDE.md) |
| `notes/request.md` · `notes/keep.md` | 요청서와 기대값의 기준 목록 |
| `.venv/` | 원본 가상환경 — C3의 비교 기준 |
| `bakerydemodb` (작업본 DB) | 올리는 동안은 기준점 복사본으로만 `migrate`를 해 본다(C8) |
| `bakerydemo/templates/base.html` · `templates/includes/header.html` · `templates/tags/top_menu.html` · `static/js/` · `static/css/` | 프런트 JS(☰)는 판 올리기와 섞지 않는다(P13 — 사람이 따로 고른다). 아이콘(P5)을 대체 패키지로 바꿀 때 `head.html` 밖이 필요하면 묻는다 |
| `Dockerfile` · `runtime.txt` · `.travis.yml` · `requirements/production.txt` · `bakerydemo/settings/production.py` | 배포 · 운영 전용 — 이번 범위 밖(`notes/problems.md` 「올리지 않은 줄」) |
| `bakerydemo/settings/dev.py` · `manage.py` | 테스트와 서버가 쓰는 설정 — 바꿀 근거가 없다 |
| `..\setup\` (키트) · `.claude/` | 키트는 저장소 밖, `.claude/`는 묻고 고친다(CLAUDE.md) |

## 정할 것 (이 기준을 쓰다 드러난 빈칸 — 사람이 정한다)

- `<새 Python>`: 목표 판을 깔 가상환경의 이름 · 자리(CLAUDE.md의 앱 Python `.\.venv`는 2022년 판이다).
- (정함 — 2026-12-09) 기준점 태그 `baseline-3`(keep.md 한 줄 = 테스트 하나인 `TEST/test_keep.py`와 `tests/expected/keep.json`을 더해 `baseline-2`에서 다시 잡음, C4 · C6 · C9가 기댄다), DB 복사본 `data/bakerydemodb.baseline-3`(git이 무시한다).
- (정함 — 2026-12-09) 기대값 자리: `tests/expected/*.json` — 2022년 원본에서 `harness/dump_expected.py`로 뜬 출력. `TEST/test_expected.py`가 지금 출력과 글자 하나까지 견준다. `TEST/*.py` 안의 기대값(기능별 테스트)도 그대로 함께 돈다.

## 하지 말 것

- 기준점 커밋(태그 `baseline-3`) 뒤 테스트 · 기대값 · 요청서 · `notes/keep.md` 수정
- 원본 가상환경(`.venv`)에 설치 · 제거, 작업본 DB(`bakerydemodb`)를 직접 바꾸는 명령(`migrate` · `flush` · `loaddata` · `load_initial_data`)
- 커밋 · 태그 · 푸시(사람이 한다)
