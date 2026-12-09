"""keep.md 한 줄마다 「지금 동작」을 관찰한다 — 기대값을 뜰 때와 견줄 때가 같은 함수를 쓴다.

- 뜰 때: `harness/dump_keep.py`가 원본(태그 legacy-start · `.venv`)에서 돌려 `keep.json`을 만든다.
- 견줄 때: `TEST/test_keep.py`가 지금 판에서 돌려 `tests/expected/keep.json`과 같은지 본다.

관찰은 유저가 보는 것만 쓴다: 화면의 글(`text_of`), 글이 나오는 순서, 링크(보이는 글자 → 주소), 응답 코드, 도착 주소,
나간 메일, API JSON 값. HTML 태그 · 클래스 · id 같은 세부는 보지 않는다(F4의 접근성 이름만 예외 — 화면 읽기 프로그램이
읽어 주는 버튼 이름이라 유저가 보는 것으로 친다).

각 함수가 받는 입력(주소 · 낱말 · 시각 · 폼 값)은 notes/keep.md 각 줄 끝에 적힌 값을 빠짐없이 옮긴 것이다.
돌려주는 값은 그 입력에서 원본이 낸 출력이고, 그대로 기대값이 된다.
"""

import re
from datetime import datetime
from unittest import mock

from django.core import mail

from TEST.pages import links_of, text_of

FIXED_NOW = datetime(2026, 12, 7, 10, 0)  # 월요일 10:00 — 시각에 따라 바뀌는 화면(매장 영업 상태)은 이 시각으로 고정

MENU = ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]
ALL_SCREENS = [
    "/", "/breads/", "/breads/bagel/", "/locations/", "/locations/akranes/", "/blog/", "/blog/wild-yeast/",
    "/blog/tags/yeast/", "/gallery/", "/about/", "/contact-us/", "/search/", "/search/?q=bread", "/nope/",
    "/breads/?page=2", "/breads/not-a-bread/",
]
BREADS = ["Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel", "Arepa", "Appam", "Anpan",
          "Anadama"]
BLOG = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
        "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]
LOCATIONS = ["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"]
CONTACT = {"subject": "Great bread", "your_name": "Kim", "your_email": "kim@example.com",
           "purpose": "Feedback", "body": "The bagel was great."}
_HOST = re.compile(r"^https?://[^/]+")
_PAGE_LINK = re.compile(r"^/(breads|blog|locations)/[^/?#]+/$")


# ── 관찰 도구 ─────────────────────────────────────────────

def _get(client, url, when=FIXED_NOW, **kwargs):
    with mock.patch("bakerydemo.locations.models.datetime") as fake:
        fake.now.return_value = when
        return client.get(url, **kwargs)


def _text(response):
    return text_of(response.content)


def found(text, phrases):
    """phrases 중 화면 글에 있는 것과 없는 것."""
    return {p: (p in text) for p in phrases}


def order_of(text, names):
    """names가 화면 글에 처음 나오는 순서. 없는 이름은 「(없음)」으로 끝에 둔다."""
    present = sorted((text.find(n), n) for n in names if n in text)
    return [n for _, n in present] + [f"(없음) {n}" for n in names if n not in text]


def links(response, keep=lambda label, href: True):
    """화면의 링크(보이는 글자, 주소)를 화면에 나오는 순서로. 글자가 빈 링크(그림만 있는 링크)는 뺀다."""
    return [[label, href] for label, href in links_of(response.content) if label and keep(label, href)]


def page_links(response):
    """개별 페이지(빵 · 글 · 매장 하나)로 가는 링크만 — 메뉴 · 목록 화면으로 가는 링크는 뺀다."""
    return links(response, lambda label, href: bool(_PAGE_LINK.match(href)))


def strip_host(value):
    if isinstance(value, str):
        return _HOST.sub("", value)
    if isinstance(value, list):
        return [strip_host(v) for v in value]
    if isinstance(value, dict):
        return {k: strip_host(v) for k, v in value.items()}
    return value


def _api(client, url):
    response = client.get(url)
    try:
        body = strip_host(response.json())
    except ValueError:
        body = None
    return response.status_code, body


def _menu(response):
    """위 메뉴 — 메뉴 글자를 가진 링크가 화면에서 처음 나오는 순서와 주소."""
    seen, out = set(), []
    for label, href in links(response):
        if label in MENU and label not in seen:
            seen.add(label)
            out.append([label, href])
    return out


# ── keep.md 줄마다 ───────────────────────────────────────

def f1(client):
    r = _get(client, "/")
    return {"status": r.status_code,
            "found": found(_text(r), ["Welcome to the Wagtail Bakery!",
                                      "A sample site designed to demonstrate the capabilities",
                                      "Our most excellent bread", "Learn more about Wagtail"]),
            "button": links(r, lambda label, href: label == "Learn more about Wagtail")}


def f2(client):
    r = _get(client, "/")
    want = {"Anadama", "Anpan", "Appam", "Arepa", "Hof", "Reykjavik", "Vik"} | set(BLOG)
    return {"links": links(r, lambda label, href: label in want)}


def f3(client):
    return {url: _menu(_get(client, url)) for url in ALL_SCREENS}


def f4(client):
    out = {}
    for url in ("/", "/breads/"):
        r = _get(client, url)
        html = r.content.decode("utf-8")
        out[url] = {"button_name_mobile_menu": 'aria-label="Mobile menu"' in html,
                    "menu": _menu(r)}
    return out


def h1(client):
    """위쪽 검색창에 bread를 넣고 보낸다 — 화면의 검색 폼이 보내는 곳 · 칸 이름대로(브라우저가 하는 일)."""
    html = _get(client, "/").content.decode("utf-8")
    form = re.search(r"<form[^>]*role=\"search\"[^>]*>(.*?)</form>", html, re.S)
    action = re.search(r'action="([^"]*)"', form.group(0)).group(1)
    name = re.search(r'<input[^>]*name="([^"]*)"', form.group(1)).group(1)
    r = client.get(action, {name: "bread"}, follow=True)
    return {"redirects": [[u, s] for u, s in r.redirect_chain], "status": r.status_code,
            "found": found(_text(r), ["You searched for “bread”"]),
            "results": page_links(r)}


def f18(client):
    out = {}
    for url in ("/nope/", "/breads/not-a-bread/"):
        r = _get(client, url)
        out[url] = {"status": r.status_code,
                    "found": found(_text(r), ["Page not found", "Sorry, this page could not be found."])}
    return out


def f5(client):
    r = _get(client, "/breads/")
    return {"order": order_of(_text(r), BREADS), "bread_links": len(page_links(r))}


def f6(client):
    text = _text(_get(client, "/breads/"))
    return {"found": found(text, ["Bolani Origin Afghanistan Type Flatbread",
                                  "Black bread Origin Scandinavia Type Rye bread",
                                  "Arepa Origin South America (Northern) Type Cornbread",
                                  "Anadama Origin United States (New England) Type Yeast bread"])}


def f7(client):
    out = {}
    for query in ("?page=1", "?page=2", "?page=abc"):
        r = _get(client, f"/breads/{query}")
        out[query] = {"status": r.status_code, "order": order_of(_text(r), BREADS), "bread_links": len(page_links(r))}
    return out


def f8(client):
    listing = _get(client, "/breads/")
    href = next((h for label, h in page_links(listing) if label.startswith("Bagel ")), None)
    r = _get(client, href) if href else None
    return {"link_from_list": href, "status": r.status_code if r else None,
            "found": found(_text(r), ["Bagel", "Though the origins of bagels are somewhat obscure",
                                      "Origin Polish/Ashkenazi Jewish", "Type Yeast bread"]) if r else None}


def f9(client):
    text = _text(_get(client, "/locations/"))
    return {"order": order_of(text, LOCATIONS),
            "found": found(text, ["Akranes Skagabraut 43, 300 Akranes, Iceland",
                                  "Hof Hof 2, Lækjarhús, 785 Öræfi, Iceland",
                                  "Höfn Hafnarbraut, 780 Höfn í Hornafirði, Iceland",
                                  "Reykjavik Laugavegur 36, 101 Reykjavík, Iceland",
                                  "Selfoss Eyravegur, 800 Selfoss, Iceland",
                                  "Vik Klettsvegi 1, 870 Vík, Iceland"])}


def f10(client):
    text = _text(_get(client, "/locations/akranes/"))
    hours = ["MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.", "THUR : 9 a.m. - 10 p.m.",
             "FRI : 9 a.m. - 6 p.m.", "SAT : 9 a.m. - 1 p.m.", "SUN : Closed"]
    return {"order": order_of(text, hours),
            "found": found(text, hours + ["Address Skagabraut 43, 300 Akranes, Iceland"])}


def f11(client):
    times = {"mon-10:00": datetime(2026, 12, 7, 10, 0), "mon-20:00": datetime(2026, 12, 7, 20, 0),
             "sun-12:00": datetime(2026, 12, 6, 12, 0)}
    out = {}
    for key, when in times.items():
        text = _text(_get(client, "/locations/akranes/", when=when))
        out[key] = found(text, ["This location is currently open", "Sorry, this location is currently closed"])
    return out


def f12(client):
    text = _text(_get(client, "/blog/"))
    order = order_of(text, BLOG)
    starts = [text.find(t) for t in order if t in text] + [text.find("Copyright")]
    byline = {}
    for i, title in enumerate(t for t in order if t in text):
        segment = text[starts[i]:starts[i + 1]]
        m = re.search(r"(\w+\.? \d{1,2}, \d{4}) by (.+?)\s*$", segment)
        byline[title] = f"{m.group(1)} by {m.group(2)}" if m else "(날짜 · 글쓴이 없음)"
    return {"order": order, "byline": byline}


def f13(client):
    r = _get(client, "/blog/")
    tags = links(r, lambda label, href: "/tags/" in href)
    out = {"tags": tags, "pages": {}}
    for label, href in tags:
        if label in ("yeast", "fire", "baking"):
            page = client.get(href, follow=True)  # 유저처럼 태그 링크를 눌러 따라간다
            out["pages"][label] = {"redirects": [[u, s] for u, s in page.redirect_chain],
                                   "posts": [[t, h] for l, h in page_links(page) for t in BLOG if l == t or l.startswith(t + " ")]}
    return out


def f14(client):
    r = client.get("/blog/tags/nope/", follow=True)
    text = _text(r)
    return {"redirects": [[u, s] for u, s in r.redirect_chain],
            "found": found(text, ['There are no blog posts tagged with "nope"']),
            "order": order_of(text, BLOG)}


def f15(client):
    text = _text(_get(client, "/blog/wild-yeast/"))
    return {"found": found(text, ["Tracking Wild Yeast", "The art of cultivating yeast", "Roberta Johnson",
                                  "Jan. 12, 2019", "Yeasts are eukaryotic, single-celled microorganisms"])}


def f16(client):
    text = _text(_get(client, "/gallery/"))
    captions = ["Yeast", "Bedouins", "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"]
    return {"found": found(text, ["Some of our best-baked images, from around the world."] + captions),
            "order": order_of(text[text.find("from around the world."):], captions)}


def f17(client):
    text = _text(_get(client, "/about/"))
    return {"found": found(text, ["Welcome to the Wagtail Demo Site!",
                                  "What does Wagtail get you that Django alone does not?"])}


def _search(client, q):
    r = client.get("/search/", {"q": q})
    text = _text(r)
    results = page_links(r)
    kinds = []
    for label, _ in results:
        kind = next((k for k in ("Blog post: ", "Location: ", "Bread ") if f"{k}{label}" in text), "(표시 없음) ")
        kinds.append(f"{kind}{label}")
    return {"status": r.status_code, "results": results, "shown_as": kinds}


def f19(client):
    out = {q: _search(client, q) for q in ("bread", "reykjavik", "icelandic")}
    out["bread"]["found"] = found(_text(client.get("/search/", {"q": "bread"})), ["You searched for “bread”"])
    return out


def f20(client):
    r = client.get("/search/", {"q": "zzzzqqqq"})
    return {"found": found(_text(r), ["No results found"]), "results": page_links(r)}


def f21(client):
    return {url: found(_text(client.get(url)), ["You didn’t search for anything!"])
            for url in ("/search/", "/search/?q=")}


def f22(client):
    text = _text(client.get("/contact-us/"))
    labels = ["Subject *", "Your Name *", "Your Email *", "Purpose *", "Body *"]
    return {"found": found(text, ["We'd love to hear from you!"] + labels + ["Comment", "Question", "Feedback"]),
            "order": order_of(text, labels),
            "choices_order": order_of(text[text.find("Purpose *"):], ["Comment", "Question", "Feedback"])}


def _mails():
    return [{"subject": m.subject, "to": m.to, "from": m.from_email, "body": m.body} for m in mail.outbox]


def f23(client):
    mail.outbox = []
    r = client.post("/contact-us/", CONTACT)
    return {"input": CONTACT, "status": r.status_code,
            "found": found(_text(r), ["Thanks! We've received your message and will get back to you shortly."]),
            "mails": _mails()}


def f24(client):
    out = {}
    for missing in ("subject", "your_name", "your_email", "body"):
        mail.outbox = []
        r = client.post("/contact-us/", {k: v for k, v in CONTACT.items() if k != missing})
        out[f"without_{missing}"] = {
            "found": found(_text(r), ["Thanks!", "Subject *", "This field is required."]),
            "mails": len(mail.outbox)}
    return out


def a1(client):
    status, body = _api(client, "/api/v2/pages/")
    return {"status": status, "total_count": body["meta"]["total_count"], "items": len(body["items"])}


def a2(client):
    _, body = _api(client, "/api/v2/pages/")
    return {"item_34": next(i for i in body["items"] if i["id"] == 34)}


def a3(client):
    return {t: _api(client, f"/api/v2/pages/?type={t}")[1]["meta"]["total_count"]
            for t in ("breads.BreadPage", "locations.LocationPage", "blog.BlogPage", "base.HomePage")}


def a4(client):
    _, child = _api(client, "/api/v2/pages/?child_of=3")
    _, slug = _api(client, "/api/v2/pages/?slug=bagel")
    return {"child_of_3": child["meta"]["total_count"], "slug_bagel_ids": [i["id"] for i in slug["items"]]}


def a5(client):
    _, hit = _api(client, "/api/v2/pages/?search=icelandic")
    _, miss = _api(client, "/api/v2/pages/?search=zzzzqqqq")
    return {"icelandic": [i["title"] for i in hit["items"]], "zzzzqqqq": miss["meta"]["total_count"]}


def a6(client):
    s1, page = _api(client, "/api/v2/pages/?limit=5&offset=5")
    s2, over = _api(client, "/api/v2/pages/?limit=500")
    s3, missing = _api(client, "/api/v2/pages/9999/")
    return {"limit5_offset5": {"status": s1, "items": len(page["items"])},
            "limit500": {"status": s2, "json": over}, "id9999": {"status": s3, "json": missing}}


def a7(client):
    status, body = _api(client, "/api/v2/pages/34/")
    return {"status": status, "title": body["title"], "type": body["meta"]["type"],
            "parent_title": body["meta"]["parent"]["title"], "parent_html_url": body["meta"]["parent"]["meta"]["html_url"]}


def a8(client):
    status, body = _api(client, "/api/v2/images/")
    return {"status": status, "total_count": body["meta"]["total_count"],
            "image_8": next(i for i in body["items"] if i["id"] == 8)}


def _keys(value):
    """JSON의 키 모양(값은 빼고) — 중첩된 dict는 안까지."""
    if isinstance(value, dict):
        return {k: _keys(v) for k, v in value.items()}
    return None


def a9(client):
    _, pages = _api(client, "/api/v2/pages/")
    _, images = _api(client, "/api/v2/images/")
    return {
        "page_list_item": sorted({str(_keys(i)) for i in pages["items"]}),
        "page_detail": {str(pid): _keys(_api(client, f"/api/v2/pages/{pid}/")[1]) for pid in (34, 62, 66)},
        "image_item": sorted({str(_keys(i)) for i in images["items"]}),
        "page_list_outer": _keys(pages), "image_list_outer": _keys(images),
    }


def d1(client):
    return {"pages": _api(client, "/api/v2/pages/")[1]["meta"]["total_count"],
            "images": _api(client, "/api/v2/images/")[1]["meta"]["total_count"]}


# keep.md의 줄 순서 그대로(아이콘 줄은 사람이 확인 — 테스트 없음)
OBSERVE = {
    "F1": f1, "F2": f2, "F3": f3, "F4": f4, "H1": h1, "F18": f18,
    "F5": f5, "F6": f6, "F7": f7, "F8": f8,
    "F9": f9, "F10": f10, "F11": f11,
    "F12": f12, "F13": f13, "F14": f14, "F15": f15,
    "F16": f16, "F17": f17,
    "F19": f19, "F20": f20, "F21": f21,
    "F22": f22, "F23": f23, "F24": f24,
    "A1": a1, "A2": a2, "A3": a3, "A4": a4, "A5": a5, "A6": a6, "A7": a7, "A8": a8, "A9": a9,
    "D1": d1,
}
