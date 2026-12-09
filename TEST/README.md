# TEST — 기능 중심 테스트

버전을 올리기 전에 **유저가 쓰는 기능**과 **외부 연동 API**가 그대로인지 지켜 줄 테스트다(AGENTS.md 「풀 방향」 1번).
이 테스트가 통과하는 동안은 기능이 살아 있다고 믿고 판을 올린다.

## 철학 (`module/app`의 기능 중심 테스트에서 가져온 것)

1. **기능이 단위다.** 함수 · 클래스가 아니라 「유저가 하는 일」 한 줄이 테스트 하나(또는 둘)다. 기능 목록은 `KEEP.md`에 사람 말로 적는다.
2. **유저가 보는 결과로 확인한다.** 화면 글자 · 링크 · 응답 코드 · JSON 값 · 나간 메일. 구현(쿼리 모양 · 함수 이름 · HTML 클래스 · jQuery/Bootstrap 속성)은 확인하지 않는다 — 그래야 판을 올려 내부가 바뀌어도 테스트가 그대로 쓰인다.
3. **맞다고 볼 값을 정해서 쓴다.** 값은 `KEEP.md`의 「정답 데이터셋」(입력 → 정답)에 적는다. 개수 · 순서 · 날짜는 예제 데이터에서 규칙으로 따져 적었고, 검색 결과처럼 규칙이 없는 것은 원본이 실제로 내는 값을 적고 그렇다고 밝혔다(KEEP.md 「기준」 칸).
4. **번호가 고리다.** 테스트 이름은 기능 번호로 시작한다(`test_f3_…` 화면 · `test_a2_…` API). 테스트 바로 위 주석 한 줄에 `KEEP.md` 표의 기능 이름을 그대로 적어, 파일만 읽어도 어느 기능인지 보이게 한다.
5. **★ 기능은 바로 그 값과 한 칸 넘은 값을 둘 다 본다.** 영업 시간(월 10시 열림 · 월 20시 닫힘 · 일요일 닫힘), 태그(맞는 글 · 안 맞는 글), 쪽 번호(1 · 2 · abc)처럼.
6. **테스트를 고쳐서 통과시키지 않는다.** 판을 올리다 실패하면 앱 코드를 고친다. 테스트와 기대값은 기준점(커밋)을 만든 뒤 고치지 않는다.
7. **잘 잡는지도 확인한다(뮤테이션).** 일부러 작은 버그를 넣어 테스트가 실패하는지 본다. 이 폴더를 만들 때 해 본 것은 KEEP.md 맨 아래에 있다.

## 실행

```
.\.venv\Scripts\python.exe manage.py test TEST
```

한 파일만: `manage.py test TEST.test_api` · 한 테스트만: `manage.py test TEST.test_search.SearchTests.test_f20_no_match_says_no_results`.

- 테스트는 **별도 테스트 DB**를 쓴다. 작업본 DB(`bakerydemodb`)는 바뀌지 않는다. 테스트가 만드는 그림 변환본은 임시 폴더에 두고(`seed.py`) `bakerydemo/media`는 건드리지 않는다.
- 데이터는 `bakerydemo/base/fixtures/bakerydemo.json`(예제 데이터 — 페이지 30개 · 그림 37개)을 클래스마다 한 번 올린다.
- 사이트 루트는 `/home/`이라 주소에는 `/home`이 붙지 않는다(`/breads/`, `/blog/` …).

## 파일

| 파일 | 내용 |
|---|---|
| `KEEP.md` | 지킬 기능 체크리스트(기능 · 정답 데이터셋 · ★) — 테스트의 근거 |
| `seed.py` | 테스트 DB에 예제 데이터를 올리는 부모 클래스 `BakeryTestCase` |
| `pages.py` | 화면 글자 · 링크 읽기 함수 |
| `test_screens.py` | 유저 화면 F1 ~ F18 (홈 · 메뉴 · 빵 · 매장 · 블로그 · 갤러리 · 소개 · 404) |
| `test_search.py` | 검색 F19 ~ F21 |
| `test_contact.py` | 문의 폼 F22 ~ F24 |
| `test_api.py` | 외부 연동 API A1 ~ A9 |
| `expected.py` | 화면 · API 출력 모으기 — 기대값을 뜰 때(`harness/dump_expected.py`)와 견줄 때가 같은 방법을 쓴다 |
| `test_expected.py` | 지금 출력을 2022년 원본 출력 파일(`tests/expected/*.json`)과 글자 하나까지 견준다(x1 ~ x6) |
| `keep_observe.py` | keep.md 한 줄마다 「지금 동작」 관찰(글 · 순서 · 링크 · 응답 코드 · 메일 · API 값) — 뜰 때(`harness/dump_keep.py`)와 견줄 때가 같은 함수를 쓴다 |
| `test_keep.py` | **keep.md 한 줄 = 테스트 하나**(35개: F1~F24 · H1 · A1~A9 · D1). 기대값은 원본(태그 legacy-start · `.venv`)에서 뜬 `tests/expected/keep.json`. 원본 버그도 지키고 주석으로 표시한다 |

## 판을 올릴 때 알아 둘 것

- `seed.py`는 Wagtail 2.x(`wagtail.core`)와 3 이상(`wagtail`) import를 둘 다 받는다.
- `test_f11`은 `bakerydemo.locations.models.datetime`을 고정해 시간을 맞춘다. 올리면서 그 코드가 바뀌면(예: `timezone.now()`) 이 고정 자리만 맞춘다 — 기대값은 바꾸지 않는다.
- 화면 JS(jQuery · Bootstrap)가 바뀌어도 통과해야 한다. 접기 동작 자체(눌러서 펼쳐지는 것)는 브라우저가 있어야 볼 수 있어 이 폴더 밖이다 — `test_f4`는 버튼과 메뉴가 화면에 들어 있는지까지만 본다.
