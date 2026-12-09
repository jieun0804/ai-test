# 지킬 기능 체크리스트 — Wagtail 8.1 · Django 6 · Python 3.12로 올리는 동안

범위: 유저가 쓰는 화면(`/`)과 외부 연동 API(`/api/v2/`)만. 관리 화면(`/admin/`)은 넣지 않는다.

- 한 줄 = 유저(또는 외부 시스템)가 하는 일 하나를 사람 말로 쓴 문장이다. 그 아래 「정답 데이터셋」은 `입력 → 정답`이다.
- ★ = 판을 올리면 깨지기 쉬운 기능(화면 JS · 날짜 · 쪽 나누기 · 정렬 · 검색 · 메일 · API 모양).
- 〔원본〕 = 규칙으로 따질 수 없어 2022년 원본 사이트가 실제로 낸 값을 정답으로 삼은 것. 표시가 없으면 예제 데이터에서 규칙(개수 · 순서 · 날짜)으로 따진 값이다.
- 데이터는 예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json` — 페이지 30개 · 그림 37개)다. 사이트 루트가 `/home/`이라 주소에 `/home`이 붙지 않는다.
- 괄호의 `F#` · `A#`은 참고용 테스트(`TEST/`)의 번호다. 「사람이 확인」은 브라우저로 사람이 본다.

## 1. 홈 · 공통 화면

- [ ] 홈 화면에 환영 문구와 소개가 보인다 〔원본〕 (F1)
  - `/` → 「Welcome to the Wagtail Bakery!」 · 「A sample site designed to demonstrate the capabilities」 · 「Our most excellent bread」 · 「Learn more about Wagtail」 버튼
- [ ] 홈 화면에 대표 빵 4개 · 대표 매장 3곳 · 최근 블로그 글 6개가 링크로 보인다 〔원본〕 (F2)
  - `/` → 빵 Anadama · Anpan · Appam · Arepa / 매장 Hof · Reykjavik · Vik / 블로그 글 6개 — 각자 상세 주소로 이어진다
- [ ] 어느 화면에서나 위쪽 메뉴로 빵 · 매장 · 블로그 · 갤러리 · 문의 · 소개로 갈 수 있다 〔원본〕 (F3)
  - 모든 화면 → Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/` (이 순서)
- [ ] ★ 좁은 화면에서는 가로 메뉴 대신 메뉴 열기 버튼(☰)이 오른쪽 위에 나타나고, 누르면 메뉴가 펼쳐지고 다시 누르면 접힌다 — **유지 필수(사람이 화면에서 확인함)** 〔원본〕 (F4 · 사람이 확인)
  - 폭 768px 미만 → 오른쪽 위에 ☰(흰 막대 세 줄) · 누르면 메뉴 6개 펼침 · 다시 누르면 접힘
  - 폭 768px 이상 → ☰ 없음 · 가로 메뉴 6개와 검색창이 보임
- [ ] ★ 아이콘이 그대로 그려진다 〔원본〕 (사람이 확인)
  - 검색창 돋보기 · 홈 「Learn more about Wagtail」 옆 화살표 · 푸터의 GitHub · Twitter · Wagtail 아이콘 → 빈 네모 없이 보인다
- [ ] 위쪽 검색창에 낱말을 넣으면 검색 결과 화면으로 간다 (F19와 함께 확인)
  - 검색창에 `bread` 입력 → `/search/?q=bread` 결과 화면
- [ ] 없는 주소는 「찾을 수 없음」 화면(404)이 나온다 (F18)
  - `/nope/` · `/breads/not-a-bread/` → 404

## 2. 빵

- [ ] ★ 빵 목록에 빵 11개가 최근 게시한 순서로 보인다 (F5)
  - `/breads/` → Bolani → Black bread → Bhakri → Bazin → Bammy → Baguette → Bagel → Arepa → Appam → Anpan → Anadama
- [ ] 빵 목록의 빵마다 원산지(Origin)와 종류(Type)가 보인다 〔원본〕 (F6)
  - Bolani → Afghanistan · Flatbread / Black bread → Scandinavia · Rye bread / Arepa → South America (Northern) · Cornbread / Anadama → United States (New England) · Yeast bread
- [ ] ★ 빵 목록은 한 쪽에 12개까지 보이고, 쪽 번호가 잘못돼도 목록이 나온다 (F7)
  - `?page=1` · `?page=2`(범위 밖) · `?page=abc` → 모두 11개 전부
- [ ] 빵을 누르면 그 빵의 설명 · 원산지 · 종류가 보인다 〔원본〕 (F8)
  - 목록의 Bagel → `/breads/bagel/` → 설명 문장 · Origin Polish/Ashkenazi Jewish · Type Yeast bread

## 3. 매장

- [ ] 매장 목록에 6곳이 이름순으로 주소와 함께 보인다 (F9)
  - `/locations/` → Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik, 각 주소(예: Akranes → Skagabraut 43, 300 Akranes, Iceland)
- [ ] 매장 상세에 요일별 영업 시간과 주소가 보인다 (F10)
  - `/locations/akranes/` → 월 9 a.m.–6 p.m. · 화 9 a.m.–8 p.m. · 수 6 a.m.–6 p.m. · 목 9 a.m.–10 p.m. · 금 9 a.m.–6 p.m. · 토 9 a.m.–1 p.m. · 일 Closed
- [ ] ★ 매장 상세에 지금 영업 중인지 닫았는지가 보인다 (F11)
  - Akranes, 월 10:00 → 「This location is currently open」
  - Akranes, 월 20:00 → 「Sorry, this location is currently closed」 (영업 시간 바로 밖)
  - Akranes, 일 12:00 → 「Sorry, this location is currently closed」 (휴무일)

## 4. 블로그

- [ ] ★ 블로그 목록에 글 6개가 최근 게시일 순서로 날짜 · 글쓴이와 함께 보인다 (F12)
  - `/blog/` → The Great Icelandic Baking Show(March 21, 2019 · Lightnin' Hopkins) → Desserts with Benefits(Feb. 24 · Olivia Ava) → Bread and Circuses(Feb. 14 · Olivia Ava) → The Joy of (Baking) Soda(Feb. 8 · 글쓴이 둘: Lightnin' Hopkins, Roberta Johnson) → The Greatest Thing Since Sliced Bread(Feb. 2) → Tracking Wild Yeast(Jan. 12)
- [ ] ★ 블로그 목록 위쪽에 태그가 보이고, 태그를 누르면 그 태그의 글만 나온다 (F13)
  - 태그 → baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
  - `/blog/tags/yeast/` → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda (그 밖의 글은 없음)
  - `/blog/tags/fire/` → Bread and Circuses 1개 · `/blog/tags/baking/` → The Greatest Thing Since Sliced Bread 1개
- [ ] 없는 태그 주소는 블로그 목록으로 돌아가며 안내 글이 보인다 〔원본〕 (F14)
  - `/blog/tags/nope/` → `/blog/`로 이동 · 「There are no blog posts tagged with "nope"」
- [ ] 블로그 글을 열면 제목 · 부제 · 글쓴이 · 날짜 · 본문이 보인다 (F15)
  - `/blog/wild-yeast/` → Tracking Wild Yeast · The art of cultivating yeast · Roberta Johnson · Jan. 12, 2019 · 본문

## 5. 갤러리 · 소개

- [ ] 갤러리에 안내 문구와 그림 설명이 보인다 〔원본〕 (F16)
  - `/gallery/` → 「Some of our best-baked images, from around the world.」 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread
- [ ] 소개 화면에 본문이 보인다 〔원본〕 (F17)
  - `/about/` → 「Welcome to the Wagtail Demo Site!」 · 「What does Wagtail get you that Django alone does not?」

## 6. 검색

- [ ] ★ 낱말로 검색하면 맞는 빵 · 매장 · 블로그 글이 종류 표시와 함께 나온다 〔원본〕 (F19)
  - `bread` → 「You searched for “bread”」 · Bread Bagel · Bread Black bread · Blog post: Bread and Circuses · Blog post: The Great Icelandic Baking Show · Blog post: The Joy of (Baking) Soda · Blog post: The Greatest Thing Since Sliced Bread
  - `reykjavik` → Location: Reykjavik
  - `icelandic` → Blog post: The Great Icelandic Baking Show 1개(Tracking Wild Yeast는 없음)
- [ ] 맞는 것이 없으면 「No results found」가 보인다 (F20)
  - `zzzzqqqq` → 「No results found」
- [ ] 검색어 없이 열면 안내 글이 보인다 (F21)
  - `/search/` · `/search/?q=` → 「You didn’t search for anything!」

## 7. 문의 폼

- [ ] 문의 화면에 안내 글과 입력 칸이 보인다 〔원본〕 (F22)
  - `/contact-us/` → 「We'd love to hear from you!」 · Subject * · Your Name * · Your Email * · Purpose *(Comment · Question · Feedback) · Body *
- [ ] ★ 올바르게 보내면 감사 글이 보이고, 문의 내용이 메일 한 통으로 나간다 (F23)
  - 5칸 모두 입력 → 「Thanks! We've received your message and will get back to you shortly.」 · 메일 1통(본문에 Subject · Your Name · Your Email · Purpose · Body 값)
- [ ] ★ 빠진 필수 칸이 있으면 감사 글 없이 폼이 다시 나오고 메일은 나가지 않는다 〔원본〕 (F24)
  - Subject · Your Name · Your Email · Body 중 하나를 빼고 → 폼이 다시 나옴 · 메일 0통
  - 오류 글 「This field is required.」는 원본이 Subject 칸 것만 보여 준다

## 8. 외부 연동 API (`/api/v2/`)

- [ ] ★ 페이지 목록은 사이트의 페이지 30개를 세어 알려 준다 (A1)
  - `/api/v2/pages/` → `meta.total_count` 30 · 한 번에 20개
- [ ] ★ 페이지 목록의 항목마다 id · 종류 · 제목 · 주소 · 처음 게시한 때가 있다 (A2)
  - id 34 → type `breads.BreadPage` · title Anadama · slug `anadama-bread` · html_url `/breads/anadama-bread/` · detail_url `/api/v2/pages/34/` · first_published_at `2019-02-10T13:00:21.882000Z` (호스트는 비교하지 않고 경로만)
- [ ] ★ 종류로 거르면 빵 11 · 매장 6 · 블로그 글 6 · 홈 1개가 나온다 (A3)
  - `?type=breads.BreadPage` → 11 · `?type=locations.LocationPage` → 6 · `?type=blog.BlogPage` → 6 · `?type=base.HomePage` → 1
- [ ] 상위 페이지 · slug로 거르면 맞는 페이지만 나온다 (A4)
  - `?child_of=3` → 11개 · `?slug=bagel` → id 39
- [ ] 낱말로 찾으면 맞는 페이지만 나온다 〔원본〕 (A5)
  - `?search=icelandic` → 「The Great Icelandic Baking Show」 1개 · `?search=zzzzqqqq` → 0개
- [ ] ★ 쪽 나누기와 허용 밖의 값은 약속한 응답 코드를 낸다 (A6)
  - `?limit=5&offset=5` → 5개 · `?limit=500` → 400 · `/api/v2/pages/9999/` → 404
- [ ] 페이지 하나를 id로 읽으면 제목 · 종류 · 상위 페이지가 나온다 (A7)
  - `/api/v2/pages/34/` → Anadama · `breads.BreadPage` · 상위 Breads(`/breads/`)
- [ ] ★ 그림 목록은 그림 37개를 세어 알려 주고, 항목마다 제목과 내려받기 주소가 있다 (A8)
  - `/api/v2/images/` → `meta.total_count` 37 · id 8 → 「Roberta Johnson」 · download_url `/media/original_images/roberta_johnson.jpeg`
- [ ] ★ API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로) 〔원본〕 (A9)
  - 페이지 목록 항목 → `id` · `title` · `meta`{`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`}
  - 페이지 상세 `meta` → 위 + `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent`
  - 그림 항목 → `id` · `title` · `meta`{`type` · `detail_url` · `tags` · `download_url`}

## 9. 데이터

- [ ] DB 데이터가 그대로다 (A1 · A8로 확인)
  - 페이지 30개(홈 1 · 빵 목록 1 + 빵 11 · 매장 목록 1 + 매장 6 · 블로그 목록 1 + 글 6 · 갤러리 · 문의 · 소개) · 그림 37개

## 10. 개선 요청서(`notes/request.md`)와의 대응

요청서의 「유지할 기능」 8줄은 모두 위 절들에 이미 들어 있다. 요청서 줄 → 이 파일의 항목:

| 요청서 | 이 파일 |
|---|---|
| 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | F2 · F3 · F4(유지 필수) |
| 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | F12 · F13 |
| 빵: 빵마다 원산지와 종류가 보인다 | F6 |
| 매장: 영업시간과 영업 상태 문구가 보인다 | F10 · F11 |
| 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | F19 |
| 문의: 문의를 보내면 감사 화면이 뜬다 | F23 |
| 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 | A1 · A2 · A3 · A7 · A9 |
| 데이터: DB의 페이지와 이미지가 그대로다 | 9절 · A1 · A8 |

요청서에는 없고 이 파일에만 있는 것(홈 화면 F1, 빵 목록 순서 · 쪽 나누기 F5 · F7, 갤러리 · 소개 F16 · F17, 404 F18, 문의 폼 칸 · 필수 칸 F22 · F24, 그림 API A8 등)은 원본이 하는 일이라 함께 지킨다.

## 사람이 확인하는 법 (판을 올린 뒤 매번)

- ☰ 메뉴: 창 폭을 768px 아래로 줄이거나 F12 → Ctrl+Shift+M → 오른쪽 위 ☰ → 눌러 펼침 · 다시 눌러 접힘. 지금 이 동작은 jQuery 1.12.4와 bootstrap.js 3.3.7(`data-toggle="collapse"`)에 기댄다 — 이 JS를 걷어내거나 Bootstrap을 올리면 가장 먼저 깨질 곳이다. ☰는 글꼴 아이콘이 아니라 CSS 막대 세 줄(`icon-bar`)이다.
- 아이콘: 위 「아이콘이 그대로 그려진다」의 다섯 곳을 본다.
- 기준 화면과 견주기: 헤드리스 Edge로 원본과 올린 뒤를 같은 크기로 찍어 견준다.
  `msedge --headless=new --window-size=480,800 --screenshot=<경로>\narrow.png http://127.0.0.1:8040/` (좁은 화면) · `--window-size=1200,800` (넓은 화면)

## 범위 밖

- 관리 화면(`/admin/`) · 문서 API(`/api/v2/documents/`) · 사이트맵 내용
- 지도(Google Map 키 없음) · 외부 사이트 링크 · 그림 크기 변환 결과

## 뮤테이션 확인 (테스트가 잡는지)

앱 코드에 작은 버그를 일부러 넣고 `manage.py test TEST`를 돌려 실패하는지 본 뒤 `git checkout`으로 되돌렸다(앱 코드는 바뀌지 않았다).

| 넣은 버그 | 파일 | 잡은 테스트 |
|---|---|---|
| 빵 한 쪽 12개 → 5개 | `breads/models.py` `paginate` | F5 · F6 · F7 · F8 |
| 블로그 정렬 뒤집기(`-date_published` → `date_published`) | `blog/models.py` `get_context` | F12 · F14 |
| 영업 중 판정 조건 뒤집기(`opening_time__lte` → `__gte`) | `locations/models.py` `is_open` | F11 |
| 그림 API 끄기 | `api.py` | A8 |
| 빵 페이지 API에 필드 하나 더하기(`api_fields = [APIField('introduction')]`) | `breads/models.py` | A9 |
| 블로그 정렬 뒤집기 — 원본 출력 파일과 견주기 | `blog/models.py` `get_context` | x1(`/blog/` · `/blog/tags/nope/` 화면이 원본과 다름) |
