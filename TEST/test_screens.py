"""유저 화면 `/` 의 기능 중심 테스트 (지킬 기능 F1 ~ F12).

기능 목록과 정답 데이터는 TEST/KEEP.md 의 번호와 같다. 테스트 이름은 기능 번호로 시작하고(test_f3_…),
바로 위 주석 한 줄에 그 기능 이름을 KEEP.md 표의 말 그대로 적는다.
확인은 유저가 화면에서 보는 글자 · 링크로만 한다(HTML 구조 · 클래스 · 쿼리 모양은 보지 않는다).
"""

from datetime import datetime
from unittest import mock

from TEST.pages import appears_in_order, body_of, links_of
from TEST.seed import BakeryTestCase

BREADS_NEWEST_FIRST = [
    "Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel", "Arepa", "Appam", "Anpan", "Anadama",
]
BLOG_NEWEST_FIRST = [
    "The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
    "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast",
]


class ScreenTestCase(BakeryTestCase):
    def page(self, url, status=200):
        response = self.client.get(url)
        self.assertEqual(response.status_code, status, f"{url} 응답 코드 {response.status_code}(기대 {status})")
        return response

    def text(self, url):
        return body_of(self.page(url))


class HomeTests(ScreenTestCase):
    # F1 홈 화면에 환영 문구와 소개가 보인다
    def test_f1_home_shows_welcome_and_intro(self):
        text = self.text("/")
        for expected in ("Welcome to the Wagtail Bakery!", "A sample site designed to demonstrate the capabilities",
                         "Our most excellent bread"):
            self.assertIn(expected, text, f"홈 화면에 「{expected}」가 없다")

    # F2 홈 화면에 대표 빵 4개 · 대표 매장 3곳 · 최근 블로그 글 6개가 링크로 보인다
    def test_f2_home_features_breads_locations_and_posts(self):
        page = self.page("/").content
        hrefs = {href for _, href in links_of(page)}
        expected = {
            "/breads/anadama-bread/", "/breads/anpan/", "/breads/appam-hoppers/", "/breads/arepa/",
            "/locations/new-york/", "/locations/reykjavik/", "/locations/london/",
            "/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/icelandic-baking/",
            "/blog/joy-baking-soda/", "/blog/sliced-bread/", "/blog/desserts-benefits/",
        }
        self.assertEqual(expected - hrefs, set(), f"홈 화면에 빠진 링크: {sorted(expected - hrefs)}")


class MenuTests(ScreenTestCase):
    # F3 어느 화면에서나 위쪽 메뉴로 빵 · 매장 · 블로그 · 갤러리 · 문의 · 소개로 갈 수 있다
    def test_f3_top_menu_on_every_screen(self):
        expected = [("Breads", "/breads/"), ("Locations", "/locations/"), ("Blog", "/blog/"),
                    ("Gallery", "/gallery/"), ("Contact Us", "/contact-us/"), ("About", "/about/")]
        for url in ("/", "/breads/", "/breads/bagel/", "/locations/akranes/", "/blog/wild-yeast/", "/search/?q=bread"):
            with self.subTest(url=url):
                menu = links_of(self.page(url).content, within="main-navigation")
                self.assertEqual(menu, expected, f"{url} 의 위쪽 메뉴가 {menu}")

    # F4 좁은 화면에서는 메뉴 열기 버튼(☰)이 있고, 눌러 열 메뉴가 그 화면에 들어 있다
    def test_f4_mobile_menu_button_and_menu_exist(self):
        for url in ("/", "/breads/"):
            with self.subTest(url=url):
                content = self.page(url).content.decode("utf-8")
                self.assertIn('aria-label="Mobile menu"', content, f"{url} 에 모바일 메뉴 버튼이 없다")
                self.assertIn('id="main-navigation"', content, f"{url} 에 접었다 펼 메뉴가 없다")


class BreadTests(ScreenTestCase):
    # F5 빵 목록에 판매 중인 빵 11개가 최근 게시한 순서로 보인다
    def test_f5_bread_list_shows_all_newest_first(self):
        text = self.text("/breads/")
        for name in BREADS_NEWEST_FIRST:
            self.assertIn(name, text, f"빵 목록에 「{name}」이 없다")
        misplaced = appears_in_order(text, BREADS_NEWEST_FIRST)
        self.assertIsNone(misplaced, f"빵 목록이 최근 게시순(Bolani → … → Anadama)이 아니다: 「{misplaced}」 자리가 어긋남")

    # F6 빵 목록의 빵마다 원산지(Origin)와 종류(Type)가 보인다
    def test_f6_bread_cards_show_origin_and_type(self):
        text = self.text("/breads/")
        for card in ("Bolani Origin Afghanistan Type Flatbread",
                     "Black bread Origin Scandinavia Type Rye bread",
                     "Arepa Origin South America (Northern) Type Cornbread",
                     "Anadama Origin United States (New England) Type Yeast bread"):
            self.assertIn(card, text, f"빵 목록에 「{card}」 카드가 없다")

    # F7 빵 목록은 한 쪽에 12개까지 보이고, 쪽 번호가 잘못돼도 목록이 나온다
    def test_f7_bread_list_pagination_is_safe(self):
        for url in ("/breads/", "/breads/?page=1", "/breads/?page=2", "/breads/?page=abc"):
            with self.subTest(url=url):
                text = self.text(url)
                self.assertIsNone(appears_in_order(text, BREADS_NEWEST_FIRST), f"{url} 에서 빵 11개가 다 보이지 않는다")

    # F8 빵 이름을 누르면 그 빵의 설명 · 원산지 · 종류가 보인다
    def test_f8_bread_detail_shows_description_origin_type(self):
        text = self.text("/breads/bagel/")
        for expected in ("Bagel", "widely consumed in eastern European Jewish communities",
                         "Origin Polish/Ashkenazi Jewish", "Type Yeast bread"):
            self.assertIn(expected, text, f"빵 상세(Bagel)에 「{expected}」가 없다")
        hrefs = [href for _, href in links_of(self.page("/breads/").content)]
        self.assertIn("/breads/bagel/", hrefs, "빵 목록의 Bagel이 상세로 이어지지 않는다")


class LocationTests(ScreenTestCase):
    # F9 매장 목록에 6곳이 이름순으로 주소와 함께 보인다
    def test_f9_location_list_shows_six_with_addresses(self):
        text = self.text("/locations/")
        expected = ["Akranes Skagabraut 43, 300 Akranes, Iceland", "Hof Hof 2, Lækjarhús, 785 Öræfi, Iceland",
                    "Höfn Hafnarbraut, 780 Höfn í Hornafirði, Iceland", "Reykjavik Laugavegur 36, 101 Reykjavík, Iceland",
                    "Selfoss Eyravegur, 800 Selfoss, Iceland", "Vik Klettsvegi 1, 870 Vík, Iceland"]
        self.assertIsNone(appears_in_order(text, expected), f"매장 목록이 이름순 6곳(주소 포함)이 아니다: {text[:400]}")

    # F10 매장 상세에 요일별 영업 시간과 주소가 보인다
    def test_f10_location_detail_shows_hours_and_address(self):
        text = self.text("/locations/akranes/")
        hours = ["MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.",
                 "THUR : 9 a.m. - 10 p.m.", "FRI : 9 a.m. - 6 p.m.", "SAT : 9 a.m. - 1 p.m.", "SUN : Closed"]
        self.assertIsNone(appears_in_order(text, hours), f"Akranes 영업 시간이 요일 순서대로 보이지 않는다: {text[:600]}")
        self.assertIn("Address Skagabraut 43, 300 Akranes, Iceland", text)

    # F11 매장 상세에 지금 영업 중인지(월요일 낮) 닫았는지(일요일)가 보인다
    def test_f11_location_detail_shows_open_or_closed_now(self):
        # 영업 시간 정답: Akranes 월요일 9a.m.~6p.m., 일요일 휴무. 현재 시각만 고정한다(2026-12-07은 월요일).
        for when, expected, other in ((datetime(2026, 12, 7, 10, 0), "This location is currently open", "closed"),
                                      (datetime(2026, 12, 7, 20, 0), "Sorry, this location is currently closed", "open"),
                                      (datetime(2026, 12, 6, 12, 0), "Sorry, this location is currently closed", "open")):
            with self.subTest(when=when.isoformat()):
                with mock.patch("bakerydemo.locations.models.datetime") as fake:
                    fake.now.return_value = when
                    text = self.text("/locations/akranes/")
                self.assertIn(expected, text, f"{when:%a %H:%M} 에 「{expected}」가 아니라 {other} 로 보인다")


class BlogTests(ScreenTestCase):
    # F12 블로그 목록에 글 6개가 최근 게시일 순서로 날짜 · 글쓴이와 함께 보인다
    def test_f12_blog_list_newest_first_with_date_and_authors(self):
        text = self.text("/blog/")
        self.assertIsNone(appears_in_order(text, BLOG_NEWEST_FIRST), "블로그 목록이 최근 게시일순이 아니다")
        for expected in ("March 21, 2019 by Lightnin' Hopkins", "Feb. 24, 2019 by Olivia Ava", "Feb. 14, 2019 by Olivia Ava"):
            self.assertIn(expected, text, f"블로그 목록에 「{expected}」가 없다")
        joy = text[text.index("The Joy of (Baking) Soda"):text.index("The Greatest Thing Since Sliced Bread")]
        self.assertTrue("Roberta Johnson" in joy and "Lightnin' Hopkins" in joy, f"공동 글쓴이 둘이 다 보여야 한다: {joy}")

    # F13 블로그 목록 위쪽의 태그 글자와 태그별 글 목록이 맞다
    def test_f13_tag_lists_show_only_posts_with_the_tag(self):
        shown = body_of(self.page("/blog/"))
        for tag in ("baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"):
            self.assertIn(tag, shown, f"블로그 목록에 태그 「{tag}」가 없다")
        for tag, posts in {"yeast": ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"],
                           "fire": ["Bread and Circuses"], "baking": ["The Greatest Thing Since Sliced Bread"]}.items():
            with self.subTest(tag=tag):
                text = self.text(f"/blog/tags/{tag}/")
                for title in BLOG_NEWEST_FIRST:
                    self.assertEqual(title in text, title in posts, f"태그 {tag}: 「{title}」가 {'있어야' if title in posts else '없어야'} 한다")

    # F14 없는 태그 주소는 블로그 목록으로 돌아가며 안내 글이 보인다
    def test_f14_unknown_tag_goes_back_to_blog_with_notice(self):
        response = self.client.get("/blog/tags/nope/", follow=True)
        self.assertEqual(response.redirect_chain[-1][0], "/blog/", f"이동한 곳: {response.redirect_chain}")
        text = body_of(response)
        self.assertIn('There are no blog posts tagged with "nope"', text)
        self.assertIsNone(appears_in_order(text, BLOG_NEWEST_FIRST))

    # F15 블로그 글을 열면 제목 · 글쓴이 · 날짜 · 본문이 보인다
    def test_f15_blog_post_shows_title_author_date_body(self):
        text = self.text("/blog/wild-yeast/")
        for expected in ("Tracking Wild Yeast", "The art of cultivating yeast", "Roberta Johnson", "Jan. 12, 2019",
                         "Yeasts are eukaryotic, single-celled microorganisms"):
            self.assertIn(expected, text, f"블로그 글(wild-yeast)에 「{expected}」가 없다")


class StaticPageTests(ScreenTestCase):
    # F16 갤러리에 안내 문구와 그림 설명이 보인다
    def test_f16_gallery_shows_intro_and_captions(self):
        text = self.text("/gallery/")
        for expected in ("Some of our best-baked images, from around the world.", "Yeast", "Bedouins",
                         "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"):
            self.assertIn(expected, text, f"갤러리에 「{expected}」가 없다")

    # F17 소개 화면에 본문이 보인다
    def test_f17_about_page_shows_body(self):
        text = self.text("/about/")
        for expected in ("Welcome to the Wagtail Demo Site!", "What does Wagtail get you that Django alone does not?"):
            self.assertIn(expected, text, f"소개 화면에 「{expected}」가 없다")

    # F18 없는 주소는 「찾을 수 없음」 화면(404)이 나온다
    def test_f18_unknown_address_is_404(self):
        for url in ("/nope/", "/breads/not-a-bread/"):
            with self.subTest(url=url):
                self.page(url, status=404)
