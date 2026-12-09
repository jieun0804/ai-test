"""검색 화면(`/search/`)의 기능 중심 테스트 (지킬 기능 F19 ~ F21). 번호는 TEST/KEEP.md 와 같다."""

from TEST.pages import body_of, links_of
from TEST.seed import BakeryTestCase


class SearchTests(BakeryTestCase):
    def result(self, query):
        response = self.client.get("/search/", {"q": query} if query is not None else {})
        self.assertEqual(response.status_code, 200)
        return body_of(response), links_of(response.content)

    # F19 낱말로 검색하면 맞는 빵 · 매장 · 블로그 글이 종류 표시와 함께 목록으로 나온다
    def test_f19_search_lists_matching_breads_locations_and_posts(self):
        text, links = self.result("bread")
        self.assertIn("You searched for “bread”", text)
        for expected in ("Bread Bagel", "Bread Black bread", "Blog post: Bread and Circuses",
                         "Blog post: The Great Icelandic Baking Show", "Blog post: The Joy of (Baking) Soda",
                         "Blog post: The Greatest Thing Since Sliced Bread"):
            self.assertIn(expected, text, f"「bread」 검색 결과에 「{expected}」가 없다")
        hrefs = [href for _, href in links]
        self.assertIn("/breads/bagel/", hrefs)
        self.assertIn("/blog/bread-circuses/", hrefs)
        text, _ = self.result("reykjavik")
        self.assertIn("Location: Reykjavik", text)
        text, _ = self.result("icelandic")
        self.assertIn("Blog post: The Great Icelandic Baking Show", text)
        self.assertNotIn("Blog post: Tracking Wild Yeast", text)

    # F20 맞는 것이 없으면 「No results found」가 보인다
    def test_f20_no_match_says_no_results(self):
        text, _ = self.result("zzzzqqqq")
        self.assertIn("No results found", text)
        self.assertNotIn("Blog post:", text)

    # F21 검색어 없이 열면 「You didn’t search for anything!」가 보인다
    def test_f21_empty_search_asks_for_a_word(self):
        for query in (None, ""):
            with self.subTest(query=query):
                text, _ = self.result(query)
                self.assertIn("You didn’t search for anything!", text)
