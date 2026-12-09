"""기대값 뜨기 — 2022년 원본이 실제로 낸 출력을 JSON 파일로 남긴다.

원본 가상환경으로 돌린다(기대값 = 2022년 원본의 출력, CLAUDE.md · harness/CONTRACT.md):

    .\\.venv\\Scripts\\python.exe manage.py test harness.dump_expected

- 테스트 DB에 예제 데이터(fixture)를 올리고(TEST/seed.py) 화면 · API를 연다. 모으는 방법은 `TEST/expected.py` —
  `TEST/test_expected.py`가 같은 방법으로 지금 출력을 모아 이 파일들과 견준다.
- 결과는 `data/expected/`(git이 무시한다)에 쓴다. 기대값 자리 `tests/expected/`로 옮기는 것은 사람이 한다
  (CLAUDE.md 「폴더」: Claude는 `tests/expected/`를 고치지 않는다). 다른 자리에 쓰려면 환경 변수 EXPECTED_OUT.
- 이름이 test*.py가 아니라서 `manage.py test`(전체)에는 끼지 않는다. 위처럼 이름을 붙여 부를 때만 돈다.

남기는 것(기능 번호는 notes/keep.md):
- screens.json  화면마다 응답 코드 · 보이는 글자 · 링크(F1~F18 · F20~F21 · 위쪽 검색창)
- search.json   검색 결과 화면(F19~F21)
- locations_open.json  시각을 고정한 매장 영업 상태(F11)
- contact.json  문의 폼 화면 · 보내기 결과 · 나간 메일(F22~F24)
- api.json      API 응답 JSON(A1~A9) — 주소의 호스트는 뺀다
- data.json     페이지 · 그림 수(9절)
"""

import json
import os
import sys

import django
import wagtail
from django.conf import settings

from TEST.expected import COLLECTORS, FIXED_NOW
from TEST.seed import BakeryTestCase

OUT = os.environ.get("EXPECTED_OUT") or os.path.join(settings.BASE_DIR, "data", "expected")


def write(name, data):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


class DumpExpected(BakeryTestCase):
    def test_dump(self):
        meta = {
            "source": "2022 원본 출력",
            "python_wagtail_django": [sys.version.split()[0], wagtail.__version__, django.get_version()],
            "fixed_now": FIXED_NOW.isoformat(),
        }
        for name, collect in COLLECTORS.items():
            write(name, dict(collect(self.client), _meta=meta))
