"""keep.md 기능 중심 테스트 — notes/keep.md 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」(2022년 원본의 동작)이다. 원본의 버그도 그대로 지키고,
그런 줄에는 `원본 버그(지킨다)` / `원본 특이 동작(지킨다)` 주석을 단다. 고칠지는 사람이 정한다.

- 기대값: `tests/expected/keep.json` — 원본(태그 legacy-start · `.venv`)에서 `harness/dump_keep.py`로 뜬 출력. 고치지 않는다.
- 관찰: `TEST/keep_observe.py` — 뜰 때와 같은 함수로, 화면의 글 · 순서 · 링크 · 응답 코드 · 메일 · API JSON만 본다.
- 데이터: 원본 서버와 같은 예제 데이터(fixture)를 테스트 DB에 올린다(`TEST/seed.py`). 시각에 따라 바뀌는 화면은 시각을 고정한다.
- 테스트 이름은 keep.md 줄의 번호로 시작한다(F# 화면 · A# API · H1 위쪽 검색창 · D1 데이터). keep.md의 「아이콘」 줄은
  사람이 화면으로 확인하는 줄이라 테스트가 없다.
- 실패하면 테스트와 기대값은 그대로 두고 멈춘다(CLAUDE.md 「공통 규칙」).
"""

import json
import os

from django.conf import settings

from TEST.keep_observe import OBSERVE
from TEST.seed import BakeryTestCase

EXPECTED = os.path.join(settings.BASE_DIR, "tests", "expected", "keep.json")


def _load():
    if not os.path.exists(EXPECTED):
        return None
    with open(EXPECTED, encoding="utf-8") as f:
        return json.load(f)


def _first_difference(expected, actual, path=""):
    if type(expected) is not type(actual):
        return path or "(전체)", expected, actual
    if isinstance(expected, dict):
        for key in list(expected) + [k for k in actual if k not in expected]:
            if key not in actual:
                return f"{path}/{key}", expected[key], "(빠짐)"
            if key not in expected:
                return f"{path}/{key}", "(원본에 없던 것)", actual[key]
            found = _first_difference(expected[key], actual[key], f"{path}/{key}")
            if found:
                return found
        return None
    if isinstance(expected, list):
        for i, (e, a) in enumerate(zip(expected, actual)):
            found = _first_difference(e, a, f"{path}[{i}]")
            if found:
                return found
        if len(expected) != len(actual):
            return f"{path} 개수", len(expected), len(actual)
        return None
    return None if expected == actual else (path or "(전체)", expected, actual)


class KeepTestCase(BakeryTestCase):
    expected = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.expected = _load()

    def keep(self, key):
        """keep.md 한 줄: 원본이 낸 출력(기대값)과 지금 출력이 같은지."""
        self.assertIsNotNone(self.expected, "기대값 파일이 없다: tests/expected/keep.json — 원본에서 떠서 옮겨야 한다")
        self.assertIn(key, self.expected, f"기대값 파일에 {key} 줄이 없다")
        actual = json.loads(json.dumps(OBSERVE[key](self.client), ensure_ascii=False))
        found = _first_difference(self.expected[key], actual)
        if found:
            at, e, a = found
            self.fail(f"{key}{at}: 원본과 다르다\n  원본(기대) {json.dumps(e, ensure_ascii=False)[:400]}\n"
                      f"  지금(실제) {json.dumps(a, ensure_ascii=False)[:400]}")


class HomeAndCommon(KeepTestCase):
    # F1 홈 화면에 환영 문구와 소개가 보인다
    def test_f1_home_welcome_and_intro(self):
        self.keep("F1")

    # F2 홈 화면에 대표 빵 4개 · 대표 매장 3곳 · 최근 블로그 글 6개가 링크로 보인다
    # 원본 특이 동작(지킨다): 매장 주소 이름과 제목이 어긋난다 — Hof → /locations/new-york/, Vik → /locations/london/ (예제 데이터)
    def test_f2_home_featured_links(self):
        self.keep("F2")

    # F3 어느 화면에서나 위쪽 메뉴로 빵 · 매장 · 블로그 · 갤러리 · 문의 · 소개로 갈 수 있다
    def test_f3_top_menu_on_every_screen(self):
        self.keep("F3")

    # F4 좁은 화면에서는 가로 메뉴 대신 메뉴 열기 버튼(☰)이 오른쪽 위에 나타나고, 누르면 메뉴가 펼쳐지고 다시 누르면 접힌다
    # 테스트는 버튼의 접근성 이름 「Mobile menu」와 펼칠 메뉴 링크 6개까지 본다. 나타남 · 펼침 · 접힘은 사람이 확인한다.
    def test_f4_mobile_menu_button_and_menu(self):
        self.keep("F4")

    # H1 위쪽 검색창에 낱말을 넣으면 검색 결과 화면으로 간다
    # 원본 특이 동작(지킨다): 검색 폼이 /search(빗금 없음)로 보내 /search/?q=… 로 한 번 돌아서 간다(301)
    def test_h1_header_search_goes_to_results(self):
        self.keep("H1")

    # F18 없는 주소는 「찾을 수 없음」 화면(404)이 나온다
    def test_f18_unknown_address_404(self):
        self.keep("F18")


class Breads(KeepTestCase):
    # F5 빵 목록에 빵 11개가 최근 게시한 순서로 보인다
    def test_f5_bread_list_newest_first(self):
        self.keep("F5")

    # F6 빵 목록의 빵마다 원산지(Origin)와 종류(Type)가 보인다
    def test_f6_bread_origin_and_type(self):
        self.keep("F6")

    # F7 빵 목록은 한 쪽에 12개까지 보이고, 쪽 번호가 잘못돼도 목록이 나온다
    # 원본 특이 동작(지킨다): 없는 쪽(?page=2)은 오류 없이 마지막 쪽을, 숫자가 아닌 쪽(?page=abc)은 첫 쪽을 보여 준다
    def test_f7_bread_list_pagination(self):
        self.keep("F7")

    # F8 빵을 누르면 그 빵의 설명 · 원산지 · 종류가 보인다
    def test_f8_bread_detail(self):
        self.keep("F8")


class Locations(KeepTestCase):
    # F9 매장 목록에 6곳이 이름순으로 주소와 함께 보인다
    def test_f9_location_list(self):
        self.keep("F9")

    # F10 매장 상세에 요일별 영업 시간과 주소가 보인다
    def test_f10_location_hours_and_address(self):
        self.keep("F10")

    # F11 매장 상세에 지금 영업 중인지 닫았는지가 보인다 (시각 고정: 월 10:00 · 월 20:00 · 일 12:00)
    # 원본 버그(지킨다): 매장의 시간대가 아니라 서버 시각(시간대 없는 datetime.now())으로 판정한다 — locations/models.py:185-196
    def test_f11_location_open_status(self):
        self.keep("F11")


class Blog(KeepTestCase):
    # F12 블로그 목록에 글 6개가 최근 게시일 순서로 날짜 · 글쓴이와 함께 보인다
    def test_f12_blog_list_order_date_author(self):
        self.keep("F12")

    # F13 블로그 목록 위쪽에 태그가 보이고, 태그를 누르면 그 태그의 글만 나온다
    # 원본 특이 동작(지킨다): 태그 링크가 빗금 없이(/blog/tags/yeast) 걸려 있어 /blog/tags/yeast/ 로 한 번 돌아서 간다(301)
    def test_f13_blog_tags(self):
        self.keep("F13")

    # F14 없는 태그 주소는 블로그 목록으로 돌아가며 안내 글이 보인다
    def test_f14_unknown_tag_back_to_blog(self):
        self.keep("F14")

    # F15 블로그 글을 열면 제목 · 부제 · 글쓴이 · 날짜 · 본문이 보인다
    def test_f15_blog_post(self):
        self.keep("F15")


class GalleryAndAbout(KeepTestCase):
    # F16 갤러리에 안내 문구와 그림 설명이 보인다
    def test_f16_gallery(self):
        self.keep("F16")

    # F17 소개 화면에 본문이 보인다
    def test_f17_about(self):
        self.keep("F17")


class Search(KeepTestCase):
    # F19 낱말로 검색하면 맞는 빵 · 매장 · 블로그 글이 종류 표시와 함께 나온다
    def test_f19_search_results(self):
        self.keep("F19")

    # F20 맞는 것이 없으면 「No results found」가 보인다
    def test_f20_search_no_results(self):
        self.keep("F20")

    # F21 검색어 없이 열면 안내 글이 보인다
    def test_f21_search_empty(self):
        self.keep("F21")


class Contact(KeepTestCase):
    # F22 문의 화면에 안내 글과 입력 칸이 보인다
    # 원본 특이 동작(지킨다): Your Email 칸에 you@example.com 이 미리 들어 있다(화면의 칸 값 — 이 테스트는 글만 본다)
    def test_f22_contact_form(self):
        self.keep("F22")

    # F23 올바르게 보내면 감사 글이 보이고, 문의 내용이 메일 한 통으로 나간다
    # 원본 특이 동작(지킨다): 보낸 사람이 입력한 메일과 무관하게 늘 you@example.com, 받는 곳은 us@example.com
    def test_f23_contact_send(self):
        self.keep("F23")

    # F24 빠진 필수 칸이 있으면 감사 글 없이 폼이 다시 나오고 메일은 나가지 않는다
    # 원본 버그(지킨다): 오류 글 「This field is required.」를 Subject 칸만 보여 준다 —
    # 다른 칸을 비우면 아무 안내 없이 폼만 다시 나온다(templates/base/form_page.html:29-31)
    def test_f24_contact_missing_field(self):
        self.keep("F24")


class Api(KeepTestCase):
    # A1 페이지 목록은 사이트의 페이지 30개를 세어 알려 준다
    def test_a1_page_count(self):
        self.keep("A1")

    # A2 페이지 목록의 항목마다 id · 종류 · 제목 · 주소 · 처음 게시한 때가 있다
    def test_a2_page_item_values(self):
        self.keep("A2")

    # A3 종류로 거르면 빵 11 · 매장 6 · 블로그 글 6 · 홈 1개가 나온다
    def test_a3_type_filter(self):
        self.keep("A3")

    # A4 상위 페이지 · slug로 거르면 맞는 페이지만 나온다
    def test_a4_child_of_and_slug(self):
        self.keep("A4")

    # A5 낱말로 찾으면 맞는 페이지만 나온다
    def test_a5_search(self):
        self.keep("A5")

    # A6 쪽 나누기와 허용 밖의 값은 약속한 응답 코드를 낸다
    def test_a6_paging_and_errors(self):
        self.keep("A6")

    # A7 페이지 하나를 id로 읽으면 제목 · 종류 · 상위 페이지가 나온다
    def test_a7_page_detail(self):
        self.keep("A7")

    # A8 그림 목록은 그림 37개를 세어 알려 주고, 항목마다 제목과 내려받기 주소가 있다
    def test_a8_images(self):
        self.keep("A8")

    # A9 API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로)
    def test_a9_api_shape(self):
        self.keep("A9")


class Data(KeepTestCase):
    # D1 DB 데이터가 그대로다 (페이지 30 · 그림 37)
    def test_d1_page_and_image_counts(self):
        self.keep("D1")
