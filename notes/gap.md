# 격차 분석 — 지금(2022) → Wagtail 8.1 · Django 6 · Python 3.12

작성: 2026-12-09. 코드를 고치지 않고 읽어서 정리했다. 파일:줄은 모두 직접 열어 확인했다.
「몇 판에서 바뀌었다」 같은 판별 사실은 공식 릴리스 노트를 이번에 확인하지 않은 것이라 「추측」으로 표시했다 — `/analyze-cause` 단계에서 「Upgrading Wagtail」 · 릴리스 노트로 확인한다.
기능 번호(F# · A#)는 `notes/keep.md`의 번호다.

**결론:** 지금 그대로는 목표 판이 설치되지 않는다. 설치하더라도 `wagtail.core` import와 `wagtailfontawesome` 때문에 모든 화면이 열리지 않을 가능성이 크다. 예제 데이터의 `wagtailsearch.query` 때문에 참고용 테스트 32개가 데이터를 올리지 못해 모두 실패할 것이다.

## 1. 올리기를 막는 것

| # | 막는 것 | 근거(파일:줄) | 왜 막나 | 영향 |
|---|---|---|---|---|
| B1 | 판 고정이 목표 판보다 낮다 | `requirements/base.txt`: `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `wagtailfontawesome<1.2` · `django-debug-toolbar<4` | 이 범위로는 목표 판을 설치할 수 없다 | 설치 |
| B2 | 의존성 사슬: Wagtail 2.16 → Pillow 10 미만 | `setup/lock-2022.txt`: `wagtail==2.16.3` · `pillow==9.5.0` | Pillow 9.5에는 Python 3.12용 설치 파일이 없다. Wagtail부터 올려야 풀린다 | 설치 |
| B3 | `wagtail.core` import (3.0에서 `wagtail`로 이동, 옛 이름은 5.0에서 제거 — 추측) | `base/blocks.py:3` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/templatetags/navigation_tags.py:3` · `search/views.py:5` · `urls.py:9` · `base/management/commands/load_initial_data.py:8` | ImportError가 나서 앱이 뜨지 않는다 | **모든 화면 · API** |
| B4 | 설정의 앱 이름 `'wagtail.core'` | `settings/base.py:60` | 앱 이름이 `'wagtail'`로 바뀌었다(추측: 3.0) | 서버 기동 |
| B5 | 마이그레이션 8개 파일이 `wagtail.core.blocks` · `wagtail.core.fields`를 import | 예: `base/migrations/0001_initial.py:8-9` | `migrate`와 테스트 DB 생성에서 ImportError | 테스트 DB · 배포 |
| B6 | 편집 패널 옛 이름(`wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` — 3.0에서 바뀜, 5.0에서 제거 — 추측) | `base/models.py:8-14,19` · `blog/models.py:13,16,18,38` · `breads/models.py:7-8,14` · `locations/models.py:10,13` | 관리 화면용 코드지만 모델을 import하는 순간 실패한다 | **모든 화면 · API** |
| B7 | `wagtail.contrib.modeladmin` (6.0에서 코어에서 빠져 별도 패키지로 — 추측) | `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72` | `wagtail_hooks`는 서버가 뜰 때 읽힌다. `/admin/`은 범위 밖이지만 서버 기동을 막는다 | 서버 기동 |
| B8 | `wagtailfontawesome`이 `wagtail.core.hooks` · `pkg_resources`에 기댄다(유지보수 끊긴 패키지) | `.venv/.../wagtailfontawesome/wagtail_hooks.py:2,11` · `settings/base.py:65` · 공개 화면 `templates/includes/head.html:30-31` | 패키지가 import되지 않으면, 공개 화면 템플릿이 이 태그를 쓰므로 모든 화면이 500이 된다 | **모든 화면** |
| B9 | 검색 `Query` 모델 이동(`wagtail.search.models` → `wagtail.contrib.search_promotions`, 6.0에서 옛 자리 제거 — 추측) | `search/views.py:6,38,41` | ImportError | 검색 F19~F21 |
| B10 | 예제 데이터에 옛 모델 라벨이 있다 | `base/fixtures/bakerydemo.json`: `wagtailsearch.query` 3개 · `wagtailsearch.querydailyhits` 3개 | 모델이 옮겨지면 `loaddata`가 실패한다 → `load_initial_data`와 `TEST/seed.py`가 데이터를 못 올린다 | **테스트 32개 전부** · 작업본 DB 다시 만들기 |
| B11 | `django-debug-toolbar<4`가 기본 설정 · URL에 박혀 있다 | `settings/base.py:66,78` · `urls.py:5,24` | 3.x는 Django 6을 지원하지 않을 것(추측). 개발용인데 운영 설정에도 들어 있다 | 서버 기동 |
| B12 | Python 판이 박힌 배포 파일 | `Dockerfile:1,33` (`python:3.9`) · `runtime.txt` (`python-3.10.2`) · `.travis.yml` | 목표 Python 3.12와 다르다 | 배포 |
| B13 | 운영 의존성이 오래됐다 | `requirements/production.txt`: `elasticsearch==5.5.3` · `boto3==1.9.189` · `botocore<1.13` · `django-storages<1.9` · `whitenoise<5.1` · `dj-database-url==0.4.1` · `psycopg2<3` / `settings/production.py:51,54` (`elasticsearch5` 백엔드) | ES5 백엔드는 이미 제거됐고, 이 판들은 Python 3.12 · Django 6을 지원하지 않을 것(추측) | 운영 배포 |

## 2. 올리면 깨질 수 있는 기능

| 깨질 수 있는 기능 | keep 번호 | 근거(파일:줄) | 무엇이 바뀌어 깨지나 | 위험 |
|---|---|---|---|---|
| 모든 화면이 열린다 | F1~F24 | `templates/includes/head.html:30-31` · `navigation_tags.py:3` · `urls.py:9` | B3 · B8 중 하나만 남아도 500 | 높음 |
| ☰ 메뉴가 나타나고 펼쳐지고 접힌다 | F4 · 사람이 확인 | `templates/includes/header.html:8` (`data-toggle="collapse"`) · `templates/base.html:42-43` · `templates/tags/top_menu.html` (`data-toggle="dropdown"`) | 판 올리기로는 그대로다. 프런트 단계에서 jQuery · Bootstrap 3을 바꾸면 깨진다(Bootstrap 5는 `data-bs-toggle`) | 높음(프런트 단계) |
| 아이콘이 그려진다 | 사람이 확인 | `includes/footer.html:9-27` · `tags/breadcrumbs.html:11` · `static/css/main.css:849-851` (`font-family: FontAwesome; content:"\f18e"`) · `search/search_box.html:8` (`glyphicon`) | FontAwesome 4 글꼴은 `wagtailfontawesome`(B8)이 실어 준다. glyphicon은 Bootstrap 3 글꼴 | 높음 |
| 검색 결과 | F19~F21 | `search/views.py:6,26-36,38-41` | B9 import. 백엔드가 바뀌면 결과 · 순서가 달라질 수 있다(추측) | 높음 |
| 문의 폼 전송과 메일 | F22~F24 | `base/models.py:342-` · `templates/base/form_page.html:29-31` | 폼 메일 본문 형식과 Django 5 이후 폼 렌더링이 바뀔 수 있다(추측) | 중간 |
| 블로그 날짜 · 글쓴이 · 태그 | F12~F15 | `templates/blog/blog_index_page.html:38-39` · `blog/models.py:133-` · `blog/models.py:18,38` | 날짜 형식이 `USE_L10N`(`settings/base.py:152`, Django 5.0에서 제거 — 추측) 뒤에도 「Feb. 24, 2019」인지. 태그 경로는 `routable_page`에 기댄다 | 중간 |
| 빵 · 매장 · 갤러리 · 소개 본문 | F5~F10 · F16 · F17 | `StreamField(...)`: `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · `base/blocks.py:3` | StreamField 저장 방식(`use_json_field`)이 바뀌어 새 마이그레이션이 생긴다(추측) | 중간 |
| 매장 영업 중 표시 | F11 | `locations/models.py:185-196` (`datetime.now()`) | 판 올리기와는 거의 무관. 테스트가 이 줄의 `datetime`을 고정하므로 `timezone.now()`로 바꾸면 고정 자리가 어긋난다 | 낮음 |
| 빵 목록 쪽 나누기 | F7 | `breads/models.py:195-206` | 그대로일 것 | 낮음 |
| API 개수 · 필드 · 응답 코드 | A1~A9 | `bakerydemo/api.py` (기본 엔드포인트 그대로) | Wagtail이 `meta`에 필드를 더하거나 빼면 그대로 반영된다. `limit` 기본값 · 최대값, 기본 정렬도 바뀔 수 있다(추측) | 중간~높음 |
| 그림 내려받기 주소 | A8 | `settings/base.py` `MEDIA_URL` · Pillow · Willow 판이 오름(B2) | 원본 주소는 유지될 것. 크기 변환본 파일 이름은 바뀔 수 있다(화면 모양만) | 낮음 |
| 데이터가 그대로(페이지 30 · 그림 37) | 9절 · A1 · A8 | B5 · B10 | `migrate`가 작업본 DB를 바꾼다. 기준점 DB 복사본이 먼저 있어야 한다 | 중간 |

## 3. 사람이 정한 것 (2026-12-09)

| # | 물음 | 결정 | 처리 |
|---|---|---|---|
| D1 | B10 예제 데이터 문제를 어디서 고치나(fixture vs `TEST/seed.py`) | **fixture를 바꾼다** | 아래 4절 |
| D2 | B8 `wagtailfontawesome`을 무엇으로 대체하나 | **다른 패키지를 써 본다** | 아래 4절 |
| D3 | API 모양(A9)을 지킬 테스트 | **올리기 전에 테스트로 미리 만든다** | 아래 4절 |

## 4. 결정의 처리 결과

| # | 상태 | 한 일 · 근거 |
|---|---|---|
| D3 | **했다** | `TEST/test_api.py` `ApiShapeTests` 3개(페이지 목록 · 상세 · 그림 항목의 키 집합). 지금 판에서 `Ran 35 tests … OK`. 빵 페이지에 API 필드를 하나 더하는 뮤테이션을 잡는 것을 확인하고 되돌렸다. `notes/keep.md` A9의 「테스트 아직 없음」을 지웠다 |
| D1 | **작업 트리에 있음(커밋 전) — 사람이 그대로 두기로 함(2026-12-09)** | fixture에서 `wagtailsearch.query` 3건 · `querydailyhits` 3건을 지웠다(`bakerydemo.json` 48줄 삭제, 페이지 · 그림 수는 그대로). 지금 판에서 테스트 전부 통과. 같은 파일의 `wagtailcore.grouppagepermission`(`permission_type`)도 새 판에서 막힐 수 있다(추측) — 손대지 않음, `notes/problems.md` P7 |
| D2 | **멈춤** | 사람이 「아직 수정하지 마」라고 해서 시작하지 않았다. `notes/problems.md` P5 |
