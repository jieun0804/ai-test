"""기대값 파일 비교 — 지금 출력이 2022년 원본 출력(`tests/expected/`)과 글자 하나까지 같은지 본다.

기대값 = 2022년 원본이 실제로 낸 출력(CLAUDE.md · harness/CONTRACT.md). 원본에서 `harness/dump_expected.py`로 뜨고 사람이
`tests/expected/`에 옮겼다. 출력을 모으는 방법은 뜰 때와 같은 `TEST/expected.py`다.
실패하면 기대값 파일은 그대로 두고 멈춘다(CLAUDE.md 「공통 규칙」). 메시지에 다른 곳(주소 · 칸)과 앞뒤 글자를 보인다.
"""

import difflib
import json
import os

from TEST.expected import COLLECTORS, EXPECTED_DIR, load
from TEST.seed import BakeryTestCase


def _first_difference(expected, actual, path=""):
    """두 값에서 처음 다른 곳의 경로와 (기대, 실제)를 찾는다. 같으면 None."""
    if type(expected) is not type(actual):
        return path or "(전체)", expected, actual
    if isinstance(expected, dict):
        for key in sorted(set(expected) | set(actual)):
            if key not in actual:
                return f"{path}/{key}", expected[key], "(빠짐)"
            if key not in expected:
                return f"{path}/{key}", "(없던 것)", actual[key]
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
            return f"{path} 길이", len(expected), len(actual)
        return None
    return None if expected == actual else (path or "(전체)", expected, actual)


def _show(value, limit=300):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + " …"


class ExpectedFilesTestCase(BakeryTestCase):
    def compare(self, name, key=None):
        path = os.path.join(EXPECTED_DIR, name)
        self.assertTrue(os.path.exists(path), f"기대값 파일이 없다: tests/expected/{name} — 원본에서 떠서 옮겨야 한다")
        expected = load(name)
        actual = COLLECTORS[name](self.client)
        if key:  # 큰 파일은 주소마다 따로 보여 준다
            for item in sorted(set(expected[key]) | set(actual[key])):
                with self.subTest(file=name, item=item):
                    self.assert_same(expected[key].get(item, "(기대값에 없음)"), actual[key].get(item, "(지금 출력에 없음)"),
                                     f"{name} {item}")
            rest_e = {k: v for k, v in expected.items() if k != key}
            rest_a = {k: v for k, v in actual.items() if k != key}
            self.assert_same(rest_e, rest_a, name)
        else:
            self.assert_same(expected, actual, name)

    def assert_same(self, expected, actual, where):
        found = _first_difference(expected, actual)
        if not found:
            return
        at, e, a = found
        detail = ""
        if isinstance(e, str) and isinstance(a, str):
            matcher = difflib.SequenceMatcher(None, e, a)
            for tag, i1, i2, j1, j2 in matcher.get_opcodes():
                if tag != "equal":
                    detail = f"\n  앞뒤: 기대 「…{e[max(0, i1 - 60):i2 + 60]}…」\n        실제 「…{a[max(0, j1 - 60):j2 + 60]}…」"
                    break
        self.fail(f"{where}: {at} 가 원본과 다르다\n  기대(원본) {_show(e)}\n  실제(지금) {_show(a)}{detail}")


class ScreensMatchOriginal(ExpectedFilesTestCase):
    # F1~F18 · F20~F21 · 위쪽 검색창 — 화면마다 응답 코드 · 보이는 글자 · 링크가 2022년 원본과 같다
    def test_x1_screens_match_original_output(self):
        self.compare("screens.json", key="screens")


class SearchMatchesOriginal(ExpectedFilesTestCase):
    # F19~F21 — 검색 결과 화면이 2022년 원본과 같다
    def test_x2_search_matches_original_output(self):
        self.compare("search.json", key="search")


class LocationOpenMatchesOriginal(ExpectedFilesTestCase):
    # F11 — 매장 상세의 영업 상태 문구가 시각마다 2022년 원본과 같다
    def test_x3_location_open_matches_original_output(self):
        self.compare("locations_open.json")


class ContactMatchesOriginal(ExpectedFilesTestCase):
    # F22~F24 — 문의 폼 화면 · 보내기 결과 · 나간 메일이 2022년 원본과 같다
    def test_x4_contact_matches_original_output(self):
        self.compare("contact.json", key="contact")


class ApiMatchesOriginal(ExpectedFilesTestCase):
    # A1~A9 — API 응답 코드와 JSON(항목 이름과 값)이 2022년 원본과 같다
    def test_x5_api_matches_original_output(self):
        self.compare("api.json", key="api")


class DataMatchesOriginal(ExpectedFilesTestCase):
    # 9절 — 페이지 · 그림 수가 2022년 원본과 같다
    def test_x6_data_matches_original_output(self):
        self.compare("data.json")
