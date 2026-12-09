# 지킬 기능 체크리스트

기능 한 줄 = 유저(또는 외부 시스템)가 하는 일 하나를 사람 말로 쓴 문장이다. 「정답 데이터셋」은 넣은 데이터와 그때 나와야 하는 정답을 `입력 → 정답`으로 적은 것이다.
번호는 테스트 이름과 같다(`test_f3_…`). ★ = 판을 올리면 깨지기 쉬운 핵심 기능(버전이 올라가며 바뀌는 코드 · 화면 JS · 날짜 · 쪽 나누기 · 정렬 · 검색 · 메일을 쓴다). 범위는 `/`와 `/api/v2/` 뿐이다(`/admin/` 제외).

기준 열: **규칙** = 예제 데이터에서 규칙(정렬 · 개수 · 날짜)으로 따진 값, **원본** = 규칙이 없어 2022년 원본 사이트가 실제로 낸 값을 정답으로 삼은 것(그 값 자체가 옳은지는 따지지 않았다).

## 유저 화면 — `test_screens.py` · `test_search.py` · `test_contact.py`

| 번호 | 기능 | ★ | 정답 데이터셋 (입력 → 정답) | 기준 |
|---|---|---|---|---|
| F1 | 홈 화면에 환영 문구와 소개가 보인다 | | `/` → 「Welcome to the Wagtail Bakery!」 · 「A sample site designed to demonstrate the capabilities」 · 「Our most excellent bread」 | 원본 |
| F2 | 홈 화면에 대표 빵 4개 · 대표 매장 3곳 · 최근 블로그 글 6개가 링크로 보인다 | | `/` → 빵 Anadama · Anpan · Appam · Arepa, 매장 Hof · Reykjavik · Vik, 블로그 글 6개로 가는 링크 13개 | 원본 |
| F3 | 어느 화면에서나 위쪽 메뉴로 빵 · 매장 · 블로그 · 갤러리 · 문의 · 소개로 갈 수 있다 | | 6개 화면 → 메뉴 `Breads /breads/` · `Locations /locations/` · `Blog /blog/` · `Gallery /gallery/` · `Contact Us /contact-us/` · `About /about/` (이 순서) | 원본 |
| F4 | 좁은 화면(폭 768px 미만)에서는 가로 메뉴 대신 메뉴 열기 버튼(☰)이 오른쪽 위에 나타나고, 누르면 메뉴가 펼쳐진다. **유지해야 한다**(사람이 확인함) | ★ | `/` · `/breads/` → 버튼(`aria-label="Mobile menu"`)과 메뉴 요소(`id="main-navigation"`)가 있다. 폭 768px 이상에서는 ☰가 없고 가로 메뉴 6개와 검색창이 보인다. 나타남 · 펼침 · 접힘은 브라우저가 필요해 사람이 확인한다(아래 「사람이 확인」) | 원본 |
| F5 | 빵 목록에 빵 11개가 최근 게시한 순서로 보인다 | ★ | `/breads/` → Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama (이 순서) | 규칙 |
| F6 | 빵 목록의 빵마다 원산지(Origin)와 종류(Type)가 보인다 | | `/breads/` → 「Bolani Origin Afghanistan Type Flatbread」 · 「Black bread Origin Scandinavia Type Rye bread」 · 「Arepa Origin South America (Northern) Type Cornbread」 · 「Anadama Origin United States (New England) Type Yeast bread」 | 원본 |
| F7 | 빵 목록은 한 쪽에 12개까지 보이고, 쪽 번호가 잘못돼도 목록이 나온다 | ★ | 빵 11개 → `?page=1` · `?page=2`(범위 밖) · `?page=abc` 모두 11개 전부 | 규칙 |
| F8 | 빵 이름을 누르면 그 빵의 설명 · 원산지 · 종류가 보인다 | | `/breads/bagel/` → 「Origin Polish/Ashkenazi Jewish」 · 「Type Yeast bread」 · 설명 문장. 목록에서 `/breads/bagel/` 링크로 이어진다 | 원본 |
| F9 | 매장 목록에 6곳이 이름순으로 주소와 함께 보인다 | | `/locations/` → Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik 와 각 주소 | 규칙 |
| F10 | 매장 상세에 요일별 영업 시간과 주소가 보인다 | | `/locations/akranes/` → 월 9a.m.–6p.m. · 화 9–8p.m. · 수 6a.m.–6p.m. · 목 9–10p.m. · 금 9–6p.m. · 토 9–1p.m. · 일 Closed, 주소 Skagabraut 43, 300 Akranes, Iceland | 규칙 |
| F11 | 매장 상세에 지금 영업 중인지 닫았는지가 보인다 | ★ | 월 10:00 → 열림(경계 안) · 월 20:00 → 닫음(경계 밖) · 일 12:00 → 닫음(휴무). 시각은 고정해서 넣는다 | 규칙 |
| F12 | 블로그 목록에 글 6개가 최근 게시일 순서로 날짜 · 글쓴이와 함께 보인다 | ★ | `/blog/` → Icelandic(Mar 21) → Desserts(Feb 24) → Bread and Circuses(Feb 14) → Joy of Soda(Feb 8, 글쓴이 둘) → Sliced Bread(Feb 2) → Wild Yeast(Jan 12) | 규칙 |
| F13 | 블로그 목록 위쪽의 태그 글자와 태그별 글 목록이 맞다 | ★ | `/blog/tags/yeast/` → 글 3개(Wild Yeast · Bread and Circuses · Joy of Soda) · `fire/` → 1개 · `baking/` → 1개(맞는 글만, 안 맞는 글은 없다) | 규칙 |
| F14 | 없는 태그 주소는 블로그 목록으로 돌아가며 안내 글이 보인다 | | `/blog/tags/nope/` → `/blog/`로 이동 · 「There are no blog posts tagged with "nope"」 | 원본 |
| F15 | 블로그 글을 열면 제목 · 글쓴이 · 날짜 · 본문이 보인다 | | `/blog/wild-yeast/` → Tracking Wild Yeast · Roberta Johnson · Jan. 12, 2019 · 본문 | 규칙 |
| F16 | 갤러리에 안내 문구와 그림 설명이 보인다 | | `/gallery/` → 「Some of our best-baked images, from around the world.」 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread | 원본 |
| F17 | 소개 화면에 본문이 보인다 | | `/about/` → 「Welcome to the Wagtail Demo Site!」 | 원본 |
| F18 | 없는 주소는 「찾을 수 없음」 화면(404)이 나온다 | | `/nope/` · `/breads/not-a-bread/` → 404 | 규칙 |
| F19 | 낱말로 검색하면 맞는 빵 · 매장 · 블로그 글이 종류 표시와 함께 나온다 | ★ | `bread` → 빵 Bagel · Black bread, 글 4개(Bread and Circuses · Icelandic · Joy of Soda · Sliced Bread) · `reykjavik` → Location: Reykjavik · `icelandic` → 글 1개(Wild Yeast는 없다) | 원본 |
| F20 | 맞는 것이 없으면 「No results found」가 보인다 | | `zzzzqqqq` → 「No results found」 | 규칙 |
| F21 | 검색어 없이 열면 「You didn’t search for anything!」가 보인다 | | `/search/` · `?q=` → 안내 글 | 규칙 |
| F22 | 문의 화면에 안내 글과 입력 칸이 보인다 | | `/contact-us/` → 「We'd love to hear from you!」 · Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body | 원본 |
| F23 | 올바르게 보내면 감사 글이 보이고, 문의 내용이 메일 한 통으로 나간다 | ★ | 5칸 입력 → 「Thanks! We've received your message」, 메일 1통(본문에 5칸 값) | 규칙 |
| F24 | 빠진 필수 칸이 있으면 감사 글 없이 폼이 다시 나오고 메일은 나가지 않는다 | ★ | Subject · Your Name · Your Email · Body 하나씩 빼고 → 폼 다시, 메일 0통. 오류 글(「This field is required.」)은 원본이 Subject 칸 것만 보여 준다 | 원본 |

## 외부 연동 API — `test_api.py`

| 번호 | 기능 | ★ | 정답 데이터셋 (입력 → 정답) | 기준 |
|---|---|---|---|---|
| A1 | 페이지 목록은 사이트의 페이지 30개를 세어 알려 준다 | ★ | `/api/v2/pages/` → total_count 30, 한 번에 20개 | 규칙 |
| A2 | 페이지 목록의 항목마다 id · 종류 · 제목 · 주소 · 처음 게시한 때가 있다 | ★ | id 34 → type `breads.BreadPage` · slug `anadama-bread` · html_url `/breads/anadama-bread/` · detail_url `/api/v2/pages/34/` · first_published_at `2019-02-10T13:00:21.882000Z` | 규칙 |
| A3 | 종류로 거르면 빵 11 · 매장 6 · 블로그 글 6 · 홈 1개가 나온다 | ★ | `?type=breads.BreadPage` 등 → 11 · 6 · 6 · 1 | 규칙 |
| A4 | 상위 페이지로 거르면 그 아래 페이지만 나온다 | | `?child_of=3` → 11개 · `?slug=bagel` → id 39 | 규칙 |
| A5 | 낱말로 찾으면 맞는 페이지만 나온다 | | `?search=icelandic` → 「The Great Icelandic Baking Show」 1개 · `?search=zzzzqqqq` → 0개 | 원본 |
| A6 | 쪽 나누기와 허용 밖의 값은 약속한 응답 코드를 낸다 | ★ | `?limit=5&offset=5` → 5개 · `?limit=500` → 400 · `/pages/9999/` → 404 | 규칙 |
| A7 | 페이지 하나를 id로 읽으면 제목 · 종류 · 상위 페이지가 나온다 | | `/api/v2/pages/34/` → Anadama · `breads.BreadPage` · 상위 Breads(`/breads/`) | 규칙 |
| A8 | 그림 목록은 그림 37개를 세어 알려 주고, 항목마다 제목과 내려받기 주소가 있다 | ★ | `/api/v2/images/` → total_count 37 · id 8 → 「Roberta Johnson」 · `/media/original_images/roberta_johnson.jpeg` | 규칙 |
| A9 | API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로다) | ★ | 페이지 목록 항목 → `id` · `title` · `meta`{`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`} · 페이지 상세 meta → 위 + `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent` · 그림 항목 → `id` · `title` · `meta`{`type` · `detail_url` · `tags` · `download_url`} | 원본 |

API 주소의 호스트(`127.0.0.1:8000`)는 비교하지 않는다(경로만 본다).

## 사람이 확인 (판을 올린 뒤 매번)

- 창 폭을 768px 아래로 줄이거나 F12 → Ctrl+Shift+M으로 휴대폰 크기를 고른다 → 오른쪽 위에 ☰(흰 막대 세 줄)가 보인다 → 누르면 메뉴 6개(Breads · Locations · Blog · Gallery · Contact Us · About)가 펼쳐지고, 다시 누르면 접힌다.
- 폭 768px 이상에서는 ☰가 없고 가로 메뉴와 검색창이 보인다.
- 아이콘이 그대로 그려진다(FontAwesome 글꼴 → 대체해도): 검색창의 돋보기, 홈 「Learn more about Wagtail」 옆 화살표, 푸터의 GitHub · Twitter · Wagtail 아이콘. 글꼴이 안 실리면 빈 네모나 아무것도 안 보인다.
- 이 사이트의 ☰는 글꼴 아이콘이 아니라 CSS 막대 세 줄이다(`icon-bar`). 접힘 동작은 지금 jQuery 1.12.4와 bootstrap.js 3.3.7(`data-toggle="collapse"`)에 기댄다 — 이 JS를 걷어내거나 Bootstrap을 올리면 가장 먼저 깨질 곳이다.
- 기준 화면(2022년 원본): 헤드리스 Edge로 찍어 둔다. 올린 뒤 같은 명령으로 다시 찍어 견준다.
  `msedge --headless=new --window-size=480,800 --screenshot=<경로>\narrow.png http://127.0.0.1:8040/` (좁은 화면) · `--window-size=1200,800` (넓은 화면)

## 범위 밖(이 테스트가 못 지키는 것)

- 화면 JS의 실제 동작(☰를 눌러 메뉴가 펼쳐지는 것) · 아이콘이 그려지는 모양 · 그림 크기 — 브라우저가 필요하다. 올린 뒤 사람이 화면에서 확인한다(F4 비고).
- 관리 화면(`/admin/`) · 문서 API(`/api/v2/documents/`) · 사이트맵 내용.
- 지도(Google Map 키 없음) · 외부 사이트 링크.

## 뮤테이션 확인 (테스트가 잡는지)

앱 코드에 작은 버그를 일부러 넣고 `manage.py test TEST`를 돌려, 실패하는지 본 뒤 원래대로 되돌렸다(앱 코드는 바뀌지 않았다).

| 넣은 버그 | 파일 | 잡은 테스트 |
|---|---|---|
| 빵 한 쪽 12개 → 5개 | `breads/models.py` `paginate` | F5 · F6 · F7 · F8 |
| 블로그 정렬 뒤집기(`-date_published` → `date_published`) | `blog/models.py` `get_context` | F12 · F14 |
| 영업 중 판정 조건 뒤집기(`opening_time__lte` → `__gte`) | `locations/models.py` `is_open` | F11 |
| 그림 API 끄기 | `api.py` | A8 |
| 빵 페이지 API에 필드 하나 더하기(`api_fields = [APIField('introduction')]`) | `breads/models.py` | A9 |
