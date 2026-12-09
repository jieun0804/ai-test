"""기대값 모으기 — 화면 · API의 출력을 한 가지 방법으로 모은다.

같은 함수를 두 곳이 쓴다.
- `harness/dump_expected.py`: 2022년 원본(`.venv`)에서 돌려 기대값 파일을 뜬다(`data/expected/` → 사람이 `tests/expected/`로 옮김).
- `TEST/test_expected.py`: 지금 판에서 돌려, 기대값 파일과 글자 하나까지 같은지 본다.
모으는 방법이 같아야 「원본 출력 = 지금 출력」 비교가 뜻이 있다. 여기를 고치면 기대값을 다시 떠야 한다.

흔들리는 값은 고정하거나 뺀다: 매장 상세는 시각을 월요일 10:00으로 고정, 링크 중 그림 변환본(`/media/images/…` — 파일 이름이
판마다 바뀌는 것이 정상, notes/keep.md 「범위 밖」)은 뺀다, API 주소의 호스트는 뺀다.
"""

import json
import os
import re
from datetime import datetime
from unittest import mock

from django.conf import settings
from django.core import mail

from TEST.pages import links_of, text_of

EXPECTED_DIR = os.path.join(settings.BASE_DIR, "tests", "expected")
FILES = ("screens.json", "search.json", "locations_open.json", "contact.json", "api.json", "data.json")
FIXED_NOW = datetime(2026, 12, 7, 10, 0)  # 월요일 10:00 — 매장 상세 화면을 열 때 쓰는 고정 시각

SCREENS = [
    "/", "/breads/", "/breads/?page=1", "/breads/?page=2", "/breads/?page=abc", "/breads/bagel/",
    "/breads/anadama-bread/", "/locations/", "/locations/akranes/", "/locations/reykjavik/",
    "/blog/", "/blog/wild-yeast/", "/blog/tags/yeast/", "/blog/tags/fire/", "/blog/tags/baking/",
    "/gallery/", "/about/", "/contact-us/", "/search/", "/search/?q=", "/nope/", "/breads/not-a-bread/",
]
FOLLOW = ["/blog/tags/nope/"]  # 다른 곳으로 보내는 주소 — 따라간 끝 화면과 이동 경로를 남긴다
SEARCHES = ["bread", "reykjavik", "icelandic", "zzzzqqqq"]
OPEN_TIMES = {  # F11: 영업 시간 안 · 바로 밖 · 휴무일
    "mon-10:00": datetime(2026, 12, 7, 10, 0),
    "mon-20:00": datetime(2026, 12, 7, 20, 0),
    "sun-12:00": datetime(2026, 12, 6, 12, 0),
}
OPEN_TEXTS = ("This location is currently open", "Sorry, this location is currently closed")
API = [
    "/api/v2/pages/", "/api/v2/pages/?offset=20", "/api/v2/pages/34/", "/api/v2/pages/62/", "/api/v2/pages/66/",
    "/api/v2/pages/?type=breads.BreadPage", "/api/v2/pages/?type=locations.LocationPage",
    "/api/v2/pages/?type=blog.BlogPage", "/api/v2/pages/?type=base.HomePage",
    "/api/v2/pages/?child_of=3", "/api/v2/pages/?slug=bagel", "/api/v2/pages/?search=icelandic",
    "/api/v2/pages/?search=zzzzqqqq", "/api/v2/pages/?limit=5&offset=5", "/api/v2/pages/?limit=500",
    "/api/v2/pages/9999/", "/api/v2/images/", "/api/v2/images/?offset=20",
]
CONTACT_VALID = {"subject": "Great bread", "your_name": "Kim", "your_email": "kim@example.com",
                 "purpose": "Feedback", "body": "The bagel was great."}
_HOST = re.compile(r"^https?://[^/]+")


def strip_host(value):
    if isinstance(value, str):
        return _HOST.sub("", value)
    if isinstance(value, list):
        return [strip_host(v) for v in value]
    if isinstance(value, dict):
        return {k: strip_host(v) for k, v in value.items()}
    return value


def _fixed_now(when):
    patcher = mock.patch("bakerydemo.locations.models.datetime")
    fake = patcher.start()
    fake.now.return_value = when
    return patcher


def screen(response):
    content = response.content
    return {
        "status": response.status_code,
        "text": text_of(content),
        "links": [[label, href] for label, href in links_of(content) if not href.startswith("/media/images/")],
    }


def get_fixed(client, url, when=FIXED_NOW, **kwargs):
    patcher = _fixed_now(when)
    try:
        return client.get(url, **kwargs)
    finally:
        patcher.stop()


def collect_screens(client):
    screens = {url: screen(get_fixed(client, url)) for url in SCREENS}
    for url in FOLLOW:
        response = get_fixed(client, url, follow=True)
        screens[url] = dict(screen(response), redirect_chain=[[u, s] for u, s in response.redirect_chain])
    # 위쪽 검색창: 화면에 있는 검색 폼이 어디로 무엇을 보내는지
    home = get_fixed(client, "/").content.decode("utf-8")
    form = re.search(r'<form[^>]*role="search"[^>]*>(.*?)</form>', home, re.S)
    screens["#header-search-form"] = {
        "action": re.search(r'action="([^"]*)"', form.group(0)).group(1) if form else None,
        "method": re.search(r'method="([^"]*)"', form.group(0)).group(1) if form else None,
        "inputs": re.findall(r'<input[^>]*name="([^"]*)"', form.group(1)) if form else [],
    }
    return {"screens": screens}


def collect_search(client):
    return {"search": {q: screen(client.get("/search/", {"q": q})) for q in SEARCHES}}


def collect_locations_open(client):
    opened = {}
    for key, when in OPEN_TIMES.items():
        text = text_of(get_fixed(client, "/locations/akranes/", when=when).content)
        opened[key] = [s for s in OPEN_TEXTS if s in text]
    return {"akranes": opened}


def collect_contact(client):
    contact = {"get": screen(client.get("/contact-us/"))}
    mail.outbox = []
    response = client.post("/contact-us/", CONTACT_VALID)
    contact["post_valid"] = dict(screen(response), mails=[
        {"subject": m.subject, "to": m.to, "from": m.from_email, "body": m.body} for m in mail.outbox])
    for missing in ("subject", "your_name", "your_email", "body"):
        mail.outbox = []
        data = {k: v for k, v in CONTACT_VALID.items() if k != missing}
        response = client.post("/contact-us/", data)
        contact[f"post_without_{missing}"] = dict(screen(response), mails=len(mail.outbox))
    return {"input": CONTACT_VALID, "contact": contact}


def collect_api(client):
    api = {}
    for url in API:
        response = client.get(url)
        try:
            body = strip_host(response.json())
        except ValueError:
            body = None
        api[url] = {"status": response.status_code, "json": body}
    return {"api": api}


def collect_data(client):
    pages = client.get("/api/v2/pages/").json()["meta"]["total_count"]
    images = client.get("/api/v2/images/").json()["meta"]["total_count"]
    return {"pages_total_count": pages, "images_total_count": images}


COLLECTORS = {
    "screens.json": collect_screens,
    "search.json": collect_search,
    "locations_open.json": collect_locations_open,
    "contact.json": collect_contact,
    "api.json": collect_api,
    "data.json": collect_data,
}


def load(name, directory=EXPECTED_DIR):
    """기대값 파일 하나(`_meta` 빼고)."""
    with open(os.path.join(directory, name), encoding="utf-8") as f:
        data = json.load(f)
    data.pop("_meta", None)
    return data
