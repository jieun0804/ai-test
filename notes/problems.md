# 문제 기록 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

작성: 2026-12-09. 코드는 고치지 않고 `notes/gap.md` · `notes/keep.md`를 묶었다. **사람이 고른 결과는 바로 아래 「고른 문제」 절이다(2026-12-09).**

- 올린 기준: ① 올리기를 막는 줄(설치 · 서버 기동 · 테스트 DB 생성이 안 됨), ② `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄. 둘 다 아니면 「올리지 않은 줄」로 뺐다.
- 근거의 `B#`는 `notes/gap.md` 1절의 번호, 「gap 2절」은 깨질 수 있는 기능 표의 줄이다. 기능 번호(F# · A#)는 `notes/keep.md`.
- `notes/request.md`의 「유지할 기능」 8줄은 모두 `notes/keep.md`에 대응된다(keep.md 10절). 아래 표의 「요청서」 칸은 그 문제가 요청서의 어느 줄을 깨뜨릴 수 있는지다.
- 「추측」 = 판별 사실(몇 판에서 바뀌었나)을 릴리스 노트로 확인하지 않은 것. `/analyze-cause`에서 확인한다.
- 확인 방법의 명령은 `bakerydemo` 폴더에서 친다. `<새 Python>`은 목표 판을 깐 새 가상환경의 Python(예: `.\.venv-target\Scripts\python.exe`)이다.

## 고른 문제 (사람이 정함 — 2026-12-09, 추천안대로)

| 구분 | 문제 | 다루는 법 |
|---|---|---|
| **이번에 푼다 — 막는 것** | P1 · P2 · P3 · P4 · P5 · P6 · P7 · P8 | 하나라도 남으면 목표 판에서 서버 · 테스트 DB가 서지 않는다. CLAUDE.md 「공통 규칙」대로 목표 판으로 **한 번에** 함께 푼다 |
| **이번에 푼다 — 감시** | P9 · P10 · P11 · P12 | 따로 고칠 거리를 미리 만들지 않는다. 올린 뒤 테스트(기능별 + 원본 비교 x1~x6)가 실패하면 그때 원인을 본다 |
| **이번엔 뺀다** | P13 | 판 올리기만으로는 깨지지 않는다. 프런트 JS를 바꾸면 유지 필수인 ☰ 메뉴가 깨질 위험만 생기므로 섞지 않는다. 따로 다룰지는 나중에 사람이 정한다 → 「올리지 않은 줄」 |
| 그대로 뺀 줄 | 「올리지 않은 줄」의 6줄(B12 · B13 · F11 등) | 바꾸지 않는다. F11은 테스트 F11 · x3이 지킨다 |

- 묶음 A · B · C는 위 「이번에 푼다」 안에서 함께 푼다. 묶음 D 중 P5(아이콘 패키지 대체)는 이번에 풀고, P13은 뺀다.
- 원인 분석 · 고치기는 이 고른 문제(P1~P12)를 한 단위로 한다 — 분석 메모 `notes/analysis-P1-P12.md`, 리뷰 `notes/review-P1-P12.md`.

## 한눈에

| # | 문제 | 종류 | 영향받는 기능 | 요청서 | 함께 풀 문제 |
|---|---|---|---|---|---|
| P1 | 판 고정과 Pillow 사슬 때문에 목표 판이 설치되지 않는다 | 막음 | 전부(설치 단계) | 전부 | 모두의 전제 |
| P2 | `wagtail.core` 옛 이름(코드 · 설정 · 마이그레이션) | 막음 | F1~F24 · A1~A9 | 전부 | P1 · P3 · P9 |
| P3 | 편집 패널 옛 이름(`edit_handlers` · `*ChooserPanel` · `StreamFieldPanel`) | 막음 | F1~F24 · A1~A9 | 전부 | P2 |
| P4 | `wagtail.contrib.modeladmin`이 코어에서 빠짐 | 막음 | 전부(서버 기동) | 전부 | P1 |
| P5 | `wagtailfontawesome`이 새 판에서 안 읽히고, 공개 화면 아이콘이 이 패키지에 기댐 | 막음 + 기능 | F1~F24 · 아이콘(사람이 확인) | 전부(메뉴 · 화면 전체) | P1 · P13 |
| P6 | 검색이 쓰는 `Query` 모델이 옮겨짐 | 막음 + 기능 | F19~F21 | 검색 | P2 · P7 |
| P7 | 예제 데이터(fixture)에 새 판이 모르는 모델 라벨 · 필드가 있다 | 막음 | 테스트 전부 · 9절 데이터 | 데이터 | P6 · P9 |
| P8 | `django-debug-toolbar` 3.x가 기본 설정 · URL에 박혀 있다 | 막음 | 전부(서버 기동) | 전부 | P1 |
| P9 | StreamField 저장 방식이 바뀌어 마이그레이션 · 데이터가 달라질 수 있다 | 기능 | F5~F10 · F12~F17 · 9절 | 빵 · 블로그 · 데이터 | P2 · P7 |
| P10 | API 응답 모양 · 기본값이 Wagtail 쪽 사정으로 바뀔 수 있다 | 기능 | A1~A9 | 외부 연동 API | P1 |
| P11 | 문의 폼 화면 · 메일 형식이 바뀔 수 있다 | 기능 | F22~F24 | 문의 | P1 |
| P12 | 블로그 날짜 형식과 태그 경로가 바뀔 수 있다 | 기능 | F12~F15 | 블로그 | P1 |
| P13 | ~~☰ 메뉴 접기가 jQuery 1.12 · bootstrap.js 3.3.7에 기댄다~~ **이번엔 뺌** | 기능(프런트 단계) | F4 · 사람이 확인 | 메뉴(☰) | P5 |

종류: **막음** = 이것이 남아 있으면 설치 · 기동 · 테스트가 안 된다. **기능** = 돌기는 하지만 체크리스트의 기능이 달라질 수 있다.

---

## P1. 판 고정과 Pillow 사슬 때문에 목표 판이 설치되지 않는다

- **근거:** B1 · B2. `requirements/base.txt`의 `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `wagtailfontawesome>=1.1.3,<1.2` · `django-debug-toolbar>=3.2,<4`. `setup/lock-2022.txt`의 `wagtail==2.16.3` · `pillow==9.5.0`. Wagtail 2.16이 Pillow를 10 아래로 묶고, Pillow 9.5에는 Python 3.12용 설치 파일이 없다(AGENTS.md 「겪는 문제」).
- **완료 상태:** 새 가상환경(Python 3.12)에 Wagtail 8.1 · Django 6.x와 그 의존성이 충돌 없이 설치되어 있다. `requirements/base.txt`가 그 판을 가리킨다.
- **내가 해 볼 확인:**
  1. `<새 Python> -m pip list` (또는 `py -3.12 ..\setup\kituv.py pip list -p .venv-target`) → `wagtail 8.1.x` · `Django 6.x` · `pillow 10 이상`이 보인다.
  2. `py -3.12 ..\setup\kituv.py pip check -p .venv-target` → 충돌 없음.
  3. `<새 Python> --version` → `Python 3.12.x`.
- **함께 풀 문제:** 모든 문제의 전제다. 판이 깔려야 P2~P13이 실제로 드러난다.

## P2. `wagtail.core` 옛 이름(코드 · 설정 · 마이그레이션)

- **근거:** B3 · B4 · B5. import: `base/blocks.py:3` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/templatetags/navigation_tags.py:3` · `search/views.py:5` · `urls.py:9` · `base/management/commands/load_initial_data.py:8`. 설정: `settings/base.py:60` (`'wagtail.core'`). 마이그레이션 8개 파일(예: `base/migrations/0001_initial.py:8-9`). 3.0에서 `wagtail`로 옮겨졌고 옛 이름은 5.0에서 지워졌다(추측). gap 2절 「모든 화면이 열린다」.
- **완료 상태:** 저장소에서 `wagtail.core`를 찾으면 0건이다. 새 판에서 서버가 뜨고, 새 테스트 DB가 만들어진다.
- **내가 해 볼 확인:**
  1. `git grep -n "wagtail.core" -- bakerydemo` → 결과 없음.
  2. `<새 Python> manage.py check` → `System check identified no issues`.
  3. `<새 Python> manage.py test TEST` → 테스트 DB 만들기에서 ImportError 없이 시작한다.
  4. `<새 Python> manage.py runserver 8040` → http://127.0.0.1:8040/ 이 열린다.
- **함께 풀 문제:** P3과 같은 파일(`base/models.py` 등)을 고친다 — 한 번에 푼다. 마이그레이션 파일은 P9와 얽힌다. 새 판(P1)이 깔려야 확인된다.

## P3. 편집 패널 옛 이름

- **근거:** B6. `base/models.py:8-14,19` · `blog/models.py:13,16,18,38` · `breads/models.py:7-8,14` · `locations/models.py:10,13`. 3.0에서 `wagtail.admin.panels` · `FieldPanel`로 바뀌었고 옛 이름은 5.0에서 지워졌다(추측). 관리 화면용 코드지만 모델 파일 맨 위 import라, 실패하면 모든 화면과 API가 함께 멈춘다.
- **완료 상태:** `edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 0건이고, 모델 파일이 새 판에서 import된다. `/admin/` 화면의 동작은 범위 밖이라 따지지 않는다.
- **내가 해 볼 확인:**
  1. `git grep -n -E "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- bakerydemo` → 결과 없음.
  2. `<새 Python> manage.py check` → 문제 없음.
- **함께 풀 문제:** P2와 같은 파일 — 함께 푼다.

## P4. `wagtail.contrib.modeladmin`이 코어에서 빠짐

- **근거:** B7. `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72`. 6.0에서 코어에서 빠져 별도 패키지가 됐다(추측). `wagtail_hooks`는 서버가 뜰 때 읽힌다. `/admin/`은 범위 밖이지만 서버 기동 자체를 막는다.
- **완료 상태:** 새 판에서 서버가 뜨고, `wagtail.contrib.modeladmin`을 import하는 줄이 없다(또는 별도 패키지로 옮겨 import가 된다 — 어느 쪽인지는 분석에서 정한다).
- **내가 해 볼 확인:**
  1. `git grep -n "contrib.modeladmin" -- bakerydemo` → 결과 없음(별도 패키지로 가면 그 이름만 보인다).
  2. `<새 Python> manage.py check` → 문제 없음.
- **함께 풀 문제:** P1(별도 패키지를 쓸지에 따라 설치 목록이 바뀐다).

## P5. `wagtailfontawesome`이 새 판에서 안 읽히고, 공개 화면 아이콘이 이 패키지에 기댄다

- **근거:** B8 · gap 2절 「아이콘이 그려진다」. 패키지 `.venv/.../wagtailfontawesome/wagtail_hooks.py:2` (`pkg_resources`) · `:11` (`wagtail.core.hooks`). `settings/base.py:65`. 공개 화면 `templates/includes/head.html:30-31` (`{% load wagtailfontawesome %}{% fontawesome_css %}`) — 패키지가 없으면 모든 화면이 템플릿 오류로 500이 된다. 아이콘을 쓰는 곳: `includes/footer.html:9-27` (GitHub · Twitter · 링크) · `tags/breadcrumbs.html:11` (집) · `static/css/main.css:849-851` (홈 화살표 `font-family: FontAwesome; content:"\f18e"`).
- **사람이 정한 것:** 다른 패키지로 대체한다(`notes/gap.md` 3절 D2). 아직 손대지 않았다.
- **완료 상태:** `wagtailfontawesome`이 설치 목록 · 설정 · 템플릿에 없고, 모든 화면이 열리며, 아이콘 다섯 곳이 원본처럼 그려진다.
- **내가 해 볼 확인:**
  1. `git grep -n "wagtailfontawesome\|fontawesome_css" -- bakerydemo requirements` → 결과 없음(대체 패키지 이름만 보인다).
  2. `<새 Python> manage.py test TEST` → F1~F24 통과.
  3. 브라우저로 http://127.0.0.1:8040/ → 홈 「Learn more about Wagtail」 옆 화살표, 빵부스러기의 집 아이콘(빵 목록 등 하위 화면), 푸터의 GitHub · Twitter · 링크 아이콘이 빈 네모 없이 보인다. `notes/keep.md` 「사람이 확인하는 법」의 헤드리스 Edge 명령으로 원본과 같은 크기로 찍어 견준다.
- **함께 풀 문제:** P1(설치 목록), P13(검색 상자의 `glyphicon`은 Bootstrap 3 글꼴이라 프런트를 바꿀 때 함께 본다).

## P6. 검색이 쓰는 `Query` 모델이 옮겨짐

- **근거:** B9 · gap 2절 「검색 결과」. `search/views.py:6` (`from wagtail.search.models import Query`) · `:38` (`Query.get`) · `:41` (`add_hit`). 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌고 6.0에서 옛 자리가 지워졌다(추측). 검색 백엔드(`settings/base.py`의 `wagtail.search.backends.database`)가 새 판에서 다르게 동작하면 결과 · 순서가 달라질 수 있다(추측).
- **완료 상태:** 검색 화면이 새 판에서 열리고, `notes/keep.md` 6절의 정답(「bread」 → 빵 2 · 글 4, 「reykjavik」 → 매장 1, 「icelandic」 → 글 1, 없는 낱말 → 「No results found」, 빈 검색 → 안내 글)이 그대로 나온다.
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py test TEST.test_search` → 3개 통과.
  2. 브라우저로 http://127.0.0.1:8040/search/?q=bread → 결과 6개가 「Bread」 · 「Blog post:」 표시와 함께 보인다.
- **함께 풀 문제:** P2(같은 파일 `search/views.py:5`), P7(fixture의 `wagtailsearch.query`가 같은 모델 이동 때문에 생긴 문제).

## P7. 예제 데이터(fixture)에 새 판이 모르는 모델 라벨 · 필드가 있다

- **근거:** B10 · gap 2절 「데이터가 그대로」. `bakerydemo/base/fixtures/bakerydemo.json`의 `wagtailsearch.query` 3건 · `wagtailsearch.querydailyhits` 3건. 모델이 옮겨지면(P6) `loaddata`가 실패한다 → `load_initial_data` 명령과 참고용 테스트(`TEST/seed.py`)가 데이터를 못 올려 **테스트 전부**가 실패한다.
  - 새로 찾은 것(gap.md에 없음): 같은 파일의 `wagtailcore.grouppagepermission` 6건이 `permission_type` 필드를 쓴다. 새 판에서 이 필드가 다른 모양으로 바뀌었다면 같은 이유로 `loaddata`가 실패한다(추측 — 5.1 전후). 관리 화면 권한 데이터라 유저 기능에는 쓰이지 않는다.
- **사람이 정한 것:** fixture를 바꾼다(`notes/gap.md` 3절 D1).
- **지금 상태:** 「아직 수정하지 마」 전에 `wagtailsearch.query` · `querydailyhits` 6건을 fixture에서 지운 변경이 **기준점 커밋 `6750b80`(태그 `baseline-1`)에 들어갔다**: `git diff --stat` → `bakerydemo.json | 48 ----`. 페이지 31(Root 포함) · 그림 37은 그대로이고, 지금 판(2022)에서 `manage.py test TEST` → `Ran 35 tests … OK`. 사람이 이 변경을 **그대로 두기로 했다**(2026-12-09) — 기준점 커밋에 함께 들어간다. 되돌리려면 `git checkout -- bakerydemo/base/fixtures/bakerydemo.json`. `grouppagepermission`은 손대지 않았다.
- **완료 상태:** 새 판의 빈 DB에 `loaddata`(테스트 DB와 `load_initial_data`)가 오류 없이 되고, 페이지 30(Root 빼고) · 그림 37이 그대로다. 지금 판에서도 테스트가 통과한다.
- **내가 해 볼 확인:**
  1. `git diff --stat` → fixture만, 지운 줄만 있다.
  2. `.\.venv\Scripts\python.exe manage.py test TEST` (지금 판) → 전부 통과.
  3. `<새 Python> manage.py test TEST` → 테스트 DB에 데이터가 올라간다(`loaddata` 오류 없음). A1 · A8(개수 30 · 37) 통과.
- **함께 풀 문제:** P6(같은 모델 이동), P9(새 판의 마이그레이션이 fixture 모양과 맞아야 한다).

## P8. `django-debug-toolbar` 3.x가 기본 설정 · URL에 박혀 있다

- **근거:** B11. `settings/base.py:66` (앱) · `:78` (미들웨어) · `urls.py:5` (`import debug_toolbar`) · `:24` (`__debug__/` 경로). `requirements/base.txt`의 `<4`. 3.x는 Django 6을 지원하지 않을 것(추측). 개발용인데 운영 설정(`base.py`)에도 들어 있어, import가 깨지면 모든 화면이 멈춘다.
- **완료 상태:** 새 판에서 서버가 뜨고 모든 화면이 열린다(툴바를 판을 올려 유지할지, 개발 설정으로 옮길지는 분석에서 정한다).
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py check` → 문제 없음.
  2. `<새 Python> manage.py test TEST` → 통과.
- **함께 풀 문제:** P1(설치 목록).

## P9. StreamField 저장 방식이 바뀌어 마이그레이션 · 데이터가 달라질 수 있다

- **근거:** gap 2절 「빵 · 매장 · 갤러리 · 소개 본문」 · 「데이터가 그대로」. `StreamField(...)`: `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`, 블록 `base/blocks.py:3`. 새 판에서 StreamField 저장 방식(`use_json_field`)이 바뀌어 새 마이그레이션이 생긴다(추측). `migrate`가 작업본 DB(`bakerydemodb`)를 바꾼다.
- **완료 상태:** 새 판에서 `makemigrations --check`가 바뀐 것 없음을 알리고, `migrate`한 작업본 DB에서 본문(빵 상세 설명 · 매장 설명 · 블로그 본문 · 소개 · 갤러리)이 원본처럼 보인다. 페이지 30 · 그림 37이 그대로다.
- **내가 해 볼 확인:**
  1. 작업본 DB를 먼저 복사해 둔다(`bakerydemodb` → `data/bakerydemodb.baseline-3` — 기준점 태그 `baseline-3`과 짝. `data/`는 git이 무시한다).
  2. `<새 Python> manage.py makemigrations --check --dry-run` → `No changes detected`.
  3. `<새 Python> manage.py migrate` 뒤 `<새 Python> manage.py runserver 8040` → `/breads/bagel/` · `/locations/akranes/` · `/blog/wild-yeast/` · `/about/` 본문이 원본과 같다.
  4. `<새 Python> manage.py test TEST` → F5~F10 · F12~F17 · A1 · A8 통과.
- **함께 풀 문제:** P2(마이그레이션 파일의 `wagtail.core` import를 함께 고친다), P7(fixture 모양).

## P10. API 응답 모양 · 기본값이 Wagtail 쪽 사정으로 바뀔 수 있다

- **근거:** gap 2절 「API 개수 · 필드 · 응답 코드」 · 「그림 내려받기 주소」. `bakerydemo/api.py`가 기본 엔드포인트(`PagesAPIViewSet` · `ImagesAPIViewSet` · `DocumentsAPIViewSet`)를 그대로 쓴다. Wagtail이 `meta`에 필드를 더하거나 빼면 그대로 외부에 나간다. `limit` 기본값 20 · 최대값(초과 시 400), 기본 정렬도 바뀔 수 있다(추측).
- **사람이 정한 것:** 필드 모양 테스트(A9)를 올리기 전에 만든다(`notes/gap.md` 3절 D3) — **만들었다**: `TEST/test_api.py`의 `ApiShapeTests` 3개(페이지 목록 · 페이지 상세 · 그림 항목의 키 집합). 지금 판에서 통과, 빵 페이지에 필드를 하나 더하는 뮤테이션을 잡는 것도 확인했다.
- **완료 상태:** 새 판에서 A1~A9가 모두 통과한다. 바뀐 것이 있으면 기대값을 고치지 않고, 원본 모양으로 맞출지 사람이 정한다.
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py test TEST.test_api` → 11개 통과. 실패하면 메시지의 「늘어난 필드 [...] · 빠진 필드 [...]」를 본다.
  2. 브라우저로 http://127.0.0.1:8040/api/v2/pages/34/ → `title` · `meta`의 키가 `notes/keep.md` 8절 A9와 같다.
- **함께 풀 문제:** P1(판이 깔려야 드러난다).

## P11. 문의 폼 화면 · 메일 형식이 바뀔 수 있다

- **근거:** gap 2절 「문의 폼 전송과 메일」. `base/models.py:342-` (`AbstractEmailForm`) · `templates/base/form_page.html:29-31` (오류 글은 Subject 칸만 보여 줌 — 원본 그대로). Wagtail 폼 메일 본문(`Subject: …` 줄 형식)과 Django 5 이후 폼 렌더링(라벨 · 필수 표시)이 바뀔 수 있다(추측).
- **완료 상태:** 새 판에서 `notes/keep.md` 7절이 그대로다: 입력 칸 5개와 Purpose 선택지 3개, 올바르게 보내면 감사 글과 메일 1통(본문에 5칸 값), 필수 칸이 빠지면 폼이 다시 나오고 메일 0통.
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py test TEST.test_contact` → 3개 통과.
  2. 브라우저로 http://127.0.0.1:8040/contact-us/ 에서 직접 보낸다 → 감사 글. 서버 창(콘솔 메일 백엔드 — `settings/dev.py`)에 메일 본문이 찍힌다.
- **함께 풀 문제:** P1.

## P12. 블로그 날짜 형식과 태그 경로가 바뀔 수 있다

- **근거:** gap 2절 「블로그 날짜 · 글쓴이 · 태그」. 날짜 `templates/blog/blog_index_page.html:38-39` (`{{ blog.date_published }}` — 형식 지정 없이 설정을 따름) · 설정 `settings/base.py:152` (`USE_L10N`, Django 5.0에서 제거 — 추측). 태그 경로 `blog/models.py:133-` (`RoutablePageMixin` · `@route`), 글쓴이 `blog/models.py:18,38`.
- **완료 상태:** 새 판에서 블로그 목록 날짜가 「March 21, 2019」 · 「Feb. 24, 2019」처럼 원본 형식이고, `/blog/tags/yeast/` 등 태그 경로와 없는 태그 안내(F14)가 그대로다.
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py test TEST.test_screens.BlogTests` → 4개 통과.
  2. 브라우저로 http://127.0.0.1:8040/blog/ · /blog/tags/yeast/ · /blog/tags/nope/.
- **함께 풀 문제:** P1.

## P13. ☰ 메뉴 접기가 jQuery 1.12 · bootstrap.js 3.3.7에 기댄다 — **이번엔 뺌(2026-12-09)**

> 사람이 이번 범위에서 뺐다. 아래 기록은 나중에 프런트를 따로 다룰 때를 위해 남긴다. 이번 올리기에서는 `templates/base.html` · `templates/includes/header.html` · `templates/tags/top_menu.html` · `static/js/`를 건드리지 않는다(`harness/CONTRACT.md` 「고치지 않을 파일」).


- **근거:** gap 2절 「☰ 메뉴」. `templates/includes/header.html:8` (`data-toggle="collapse" data-target="#main-navigation"`) · `templates/base.html:42-43` (`jquery-1.12.4.min.js` · `bootstrap.min.js`) · `templates/tags/top_menu.html` (`data-toggle="dropdown"`) · `templates/includes/head.html:46-47` (html5shiv · respond). `notes/keep.md` 1절: **유지 필수(사람이 화면에서 확인함)**. 판 올리기만으로는 그대로이고, 프런트 JS를 바꾸면 깨진다(Bootstrap 5는 `data-bs-toggle` · 클래스 이름이 다르다).
- **완료 상태:** 폭 768px 미만에서 ☰가 오른쪽 위에 나타나고 누르면 메뉴 6개가 펼쳐지고 다시 누르면 접힌다. 768px 이상에서는 ☰ 없이 가로 메뉴와 검색창이 보인다. 프런트 JS를 바꿨다면 지원되는 판이다.
- **내가 해 볼 확인:**
  1. `<새 Python> manage.py test TEST.test_screens.MenuTests` → 2개 통과(버튼과 메뉴가 화면에 있는지까지만 본다).
  2. 브라우저 창 폭을 768px 아래로(F12 → Ctrl+Shift+M) → ☰ → 펼침 → 접힘. 넓은 창에서는 ☰ 없음.
  3. 헤드리스 Edge로 `--window-size=480,800` · `1200,800`을 찍어 원본(`notes/keep.md` 「사람이 확인하는 법」)과 견준다.
- **함께 풀 문제:** P5(검색 상자 `glyphicon`은 Bootstrap 3 글꼴 — 아이콘과 같이 본다). AGENTS.md 「진행 방식」대로 판 올리기와 섞지 않고 프런트 단계에서 푼다.

---

## 얽힌 묶음

- **묶음 A — 같은 파일을 고친다:** P2 + P3 (+ P6의 `search/views.py:5`). 모델 파일의 import 줄이 겹친다. 따로 고치면 같은 줄을 두 번 건드린다.
- **묶음 B — 같은 모델 이동:** P6 + P7. `Query` 모델이 옮겨져서 생긴 두 문제(코드의 import, fixture의 라벨).
- **묶음 C — 마이그레이션과 데이터:** P2(마이그레이션 import) + P7(fixture) + P9(StreamField 마이그레이션). 테스트 DB와 작업본 DB가 만들어지는 길이 같다.
- **묶음 D — 아이콘과 프런트:** P5 + P13. 글꼴 아이콘(FontAwesome · glyphicon)과 Bootstrap 3가 함께 얽힌다. 다만 P5는 서버를 막으므로 판 올리기 안에서, P13은 프런트 단계에서 푼다.
- **P1은 모두의 전제**다. P4 · P8 · P10~P12는 P1과만 얽히고 서로는 독립이다.

## 올리지 않은 줄

| gap.md 줄 | 이유 |
|---|---|
| P13 ☰ 메뉴 · 프런트 JS(gap 2절 「☰ 메뉴」) | 사람이 이번 범위에서 뺐다(2026-12-09). 판 올리기만으로는 깨지지 않고, JS를 바꿀 때만 깨질 위험이 생긴다. 프런트를 따로 다룰 때 다시 고른다 |
| B12 배포 파일의 Python 판(`Dockerfile:1,33` · `runtime.txt` · `.travis.yml`) | 로컬에서 올리기를 막지 않고 체크리스트 기능과 무관하다(배포 때만 쓰인다) |
| B13 운영 의존성(`requirements/production.txt` · `settings/production.py:51,54`) | 운영 설정에서만 읽힌다(`ELASTICSEARCH_ENDPOINT`가 있을 때). 로컬 개발 설정(`settings/dev.py`)의 올리기 · 기능과 무관하다 |
| gap 2절 「모든 화면이 열린다」 | 별도 문제가 아니라 P2 · P5의 결과라 그쪽에 합쳤다 |
| gap 2절 「매장 영업 중 표시」(F11) | 판을 올려도 바뀔 근거가 없다(`locations/models.py:185-196`은 표준 `datetime.now()`와 일반 쿼리만 쓴다). **요청서 「매장: 영업 상태 문구」 줄에 해당하므로**, 올린 뒤 F11 테스트로 확인한다. 테스트의 `datetime` 고정은 코드를 바꿀 때만 문제가 된다 — 다시 문제로 올릴지는 사람이 고른다 |
| gap 2절 「빵 목록 쪽 나누기」(F7) | 깨뜨릴 근거가 없다(Django `Paginator` 그대로) |
| gap 2절 「그림 내려받기 주소」(A8) | 원본 주소는 유지될 것이고 바뀌는 것은 크기 변환본 파일 이름(화면 모양)뿐이다. API 쪽 변화는 P10에서 함께 본다 |
