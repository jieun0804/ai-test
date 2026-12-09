"""외부 연동 API(`/api/v2/`)의 기능 중심 테스트 (지킬 기능 A1 ~ A8). 번호는 TEST/KEEP.md 와 같다.

외부 시스템이 JSON으로 읽는 값이 그대로인지 본다: 개수 · 종류 · 주소 · 제목 · 응답 코드.
"""

from TEST.pages import path_of
from TEST.seed import BakeryTestCase

BREADS = ["Anadama", "Anpan", "Appam", "Arepa", "Bagel", "Baguette", "Bammy", "Bazin", "Bhakri", "Black bread", "Bolani"]


class ApiTestCase(BakeryTestCase):
    def get(self, url, status=200):
        response = self.client.get(url)
        self.assertEqual(response.status_code, status, f"{url} 응답 코드 {response.status_code}(기대 {status})")
        return response.json()

    def titles(self, url):
        return [item["title"] for item in self.get(url)["items"]]


class PagesApiTests(ApiTestCase):
    # A1 페이지 목록은 사이트의 페이지 30개를 세어 알려 준다
    def test_a1_pages_list_counts_thirty(self):
        body = self.get("/api/v2/pages/")
        self.assertEqual(body["meta"]["total_count"], 30)
        self.assertEqual(len(body["items"]), 20, "한 번에 20개까지 돌려준다")

    # A2 페이지 목록의 항목마다 id · 종류(type) · 제목 · 주소(slug · html_url) · 처음 게시한 때가 있다
    def test_a2_page_item_fields(self):
        item = next(i for i in self.get("/api/v2/pages/?limit=20")["items"] if i["title"] == "Anadama")
        self.assertEqual(item["id"], 34)
        self.assertEqual(item["meta"]["type"], "breads.BreadPage")
        self.assertEqual(item["meta"]["slug"], "anadama-bread")
        self.assertEqual(path_of(item["meta"]["html_url"]), "/breads/anadama-bread/")
        self.assertEqual(path_of(item["meta"]["detail_url"]), "/api/v2/pages/34/")
        self.assertEqual(item["meta"]["first_published_at"], "2019-02-10T13:00:21.882000Z")

    # A3 종류(type)로 거르면 빵 11 · 매장 6 · 블로그 글 6개가 나온다
    def test_a3_type_filter_counts(self):
        self.assertEqual(sorted(self.titles("/api/v2/pages/?type=breads.BreadPage")), BREADS)
        self.assertEqual(self.get("/api/v2/pages/?type=locations.LocationPage")["meta"]["total_count"], 6)
        self.assertEqual(self.get("/api/v2/pages/?type=blog.BlogPage")["meta"]["total_count"], 6)
        self.assertEqual(self.get("/api/v2/pages/?type=base.HomePage")["meta"]["total_count"], 1)

    # A4 상위 페이지(child_of)로 거르면 그 아래 페이지만 나온다
    def test_a4_child_of_filter(self):
        self.assertEqual(self.get("/api/v2/pages/?child_of=3")["meta"]["total_count"], 11)
        self.assertEqual(self.get("/api/v2/pages/?slug=bagel")["items"][0]["id"], 39)

    # A5 낱말로 찾으면(search) 맞는 페이지만 나온다
    def test_a5_search(self):
        body = self.get("/api/v2/pages/?search=icelandic")
        self.assertEqual([i["title"] for i in body["items"]], ["The Great Icelandic Baking Show"])
        self.assertEqual(self.get("/api/v2/pages/?search=zzzzqqqq")["meta"]["total_count"], 0)

    # A6 쪽 나누기(limit · offset)와 허용 밖의 값(limit 20 초과 · 없는 id)은 약속한 응답 코드를 낸다
    def test_a6_paging_and_errors(self):
        self.assertEqual(len(self.get("/api/v2/pages/?limit=5&offset=5")["items"]), 5)
        self.get("/api/v2/pages/?limit=500", status=400)
        self.get("/api/v2/pages/9999/", status=404)

    # A7 페이지 하나를 id로 읽으면 제목 · 종류 · 상위 페이지가 나온다
    def test_a7_page_detail(self):
        body = self.get("/api/v2/pages/34/")
        self.assertEqual(body["title"], "Anadama")
        self.assertEqual(body["meta"]["type"], "breads.BreadPage")
        self.assertEqual(body["meta"]["parent"]["title"], "Breads")
        self.assertEqual(path_of(body["meta"]["parent"]["meta"]["html_url"]), "/breads/")


class ImagesApiTests(ApiTestCase):
    # A8 그림 목록은 그림 37개를 세어 알려 주고, 항목마다 제목과 내려받기 주소가 있다
    def test_a8_images_list(self):
        body = self.get("/api/v2/images/")
        self.assertEqual(body["meta"]["total_count"], 37)
        item = next(i for i in self.get("/api/v2/images/?limit=20")["items"] if i["id"] == 8)
        self.assertEqual(item["title"], "Roberta Johnson")
        self.assertEqual(item["meta"]["download_url"], "/media/original_images/roberta_johnson.jpeg")


class ApiShapeTests(ApiTestCase):
    """A9 — 외부 시스템이 읽는 JSON의 모양(필드 이름)이 늘거나 줄지 않는다. 값이 아니라 키 집합을 본다."""

    LIST_ITEM_KEYS = {"id", "meta", "title"}
    LIST_META_KEYS = {"type", "detail_url", "html_url", "slug", "first_published_at", "locale"}
    DETAIL_META_KEYS = LIST_META_KEYS | {"show_in_menus", "seo_title", "search_description", "alias_of", "parent"}
    IMAGE_ITEM_KEYS = {"id", "meta", "title"}
    IMAGE_META_KEYS = {"type", "detail_url", "tags", "download_url"}

    def assert_keys(self, actual, expected, where):
        actual = set(actual)
        self.assertEqual(
            actual, expected,
            f"{where}: 늘어난 필드 {sorted(actual - expected)} · 빠진 필드 {sorted(expected - actual)}",
        )

    # A9 API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로)
    def test_a9_page_list_item_fields_unchanged(self):
        body = self.get("/api/v2/pages/")
        self.assert_keys(body, {"meta", "items"}, "페이지 목록 바깥")
        self.assert_keys(body["meta"], {"total_count"}, "페이지 목록 meta")
        for item in body["items"]:
            with self.subTest(page=item.get("title")):
                self.assert_keys(item, self.LIST_ITEM_KEYS, f"페이지 목록 항목({item.get('title')})")
                self.assert_keys(item["meta"], self.LIST_META_KEYS, f"페이지 목록 항목 meta({item.get('title')})")

    # A9 API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로)
    def test_a9_page_detail_fields_unchanged(self):
        for page_id in (34, 62, 66):  # 빵 · 블로그 글 · 매장 — 종류마다 하나
            with self.subTest(page=page_id):
                body = self.get(f"/api/v2/pages/{page_id}/")
                self.assert_keys(body, self.LIST_ITEM_KEYS, f"페이지 상세 {page_id}")
                self.assert_keys(body["meta"], self.DETAIL_META_KEYS, f"페이지 상세 {page_id} meta")
                self.assert_keys(body["meta"]["parent"], {"id", "meta", "title"}, f"페이지 상세 {page_id} parent")
                self.assert_keys(body["meta"]["parent"]["meta"], {"type", "detail_url", "html_url"},
                                 f"페이지 상세 {page_id} parent meta")

    # A9 API 항목의 필드가 늘거나 줄지 않는다(외부 시스템이 읽는 모양이 그대로)
    def test_a9_image_item_fields_unchanged(self):
        body = self.get("/api/v2/images/")
        self.assert_keys(body, {"meta", "items"}, "그림 목록 바깥")
        for item in body["items"]:
            with self.subTest(image=item.get("id")):
                self.assert_keys(item, self.IMAGE_ITEM_KEYS, f"그림 항목 {item.get('id')}")
                self.assert_keys(item["meta"], self.IMAGE_META_KEYS, f"그림 항목 {item.get('id')} meta")
