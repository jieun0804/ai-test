"""화면 읽기 함수. 테스트는 유저가 화면에서 보는 글자 · 링크로 확인한다(HTML 구조 · 클래스 이름이 아니다).

표시를 읽는 방법이 판이 바뀌어도 같도록(jQuery · Bootstrap 판이 달라져도 글자는 같다) 태그 모양에 기대지 않는다.
"""

import html
import re

_HIDDEN = re.compile(r"(?is)<(script|style|head|noscript)\b.*?</\1>")
_TAG = re.compile(r"<[^>]+>")


def text_of(content):
    """화면에 보이는 글자만 한 줄로(스크립트 · 스타일 · head 제외, 공백 정리, &#x27; 같은 문자 참조 풀기)."""
    if isinstance(content, bytes):
        content = content.decode("utf-8")
    content = _HIDDEN.sub(" ", content)
    return " ".join(html.unescape(_TAG.sub(" ", content)).split())


def body_of(response):
    """응답 본문을 화면 글자로."""
    return text_of(response.content)


def links_of(content, within=None):
    """화면의 링크 `[(보이는 글자, 주소), ...]`. within이 있으면 그 문자열이 id인 요소 안의 링크만."""
    if isinstance(content, bytes):
        content = content.decode("utf-8")
    if within:
        found = re.search(r'(?is)<(\w+)[^>]*\bid="%s"[^>]*>(.*?)</\1>' % re.escape(within), content)
        content = found.group(2) if found else ""
    return [
        (" ".join(html.unescape(_TAG.sub(" ", label)).split()), href)
        for href, label in re.findall(r'(?is)<a\b[^>]*\bhref="([^"]*)"[^>]*>(.*?)</a>', content)
    ]


def appears_in_order(text, items):
    """items가 text 안에 이 순서대로 나오는가(앞 항목 뒤에서 다음 항목을 찾는다). 못 찾은 항목 이름이나 None을 돌려준다."""
    cursor = 0
    for item in items:
        at = text.find(item, cursor)
        if at < 0:
            return item
        cursor = at + len(item)
    return None


def path_of(url):
    """http://호스트/경로 → /경로. API 주소가 호스트가 바뀌어도 같게 비교하려고 쓴다."""
    return re.sub(r"^https?://[^/]+", "", url)
