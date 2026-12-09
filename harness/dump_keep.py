"""keep.md 기대값 뜨기 — 원본(태그 legacy-start · `.venv`)이 keep.md 각 줄의 입력에 실제로 낸 출력을 `keep.json`으로.

원본 코드(태그 legacy-start)를 꺼낸 자리에서 원본 가상환경으로 돌린다. 이 파일과 `TEST/`는 원본에 없으므로
이 저장소 루트를 PYTHONPATH 뒤쪽에 둔다(앱 코드 `bakerydemo`는 꺼낸 원본 쪽이 먼저 잡힌다):

    git worktree add data/legacy-start legacy-start
    cd data/legacy-start
    PYTHONPATH=<이 저장소 루트> <이 저장소>/.venv/Scripts/python.exe manage.py test harness.dump_keep

- 결과는 `<이 저장소>/data/expected/keep.json`(git이 무시한다). 기대값 자리 `tests/expected/`로 옮기는 것은 사람이 한다.
  다른 자리에 쓰려면 환경 변수 EXPECTED_OUT.
- 관찰 방법은 `TEST/keep_observe.py` — `TEST/test_keep.py`가 같은 방법으로 지금 출력을 관찰해 이 파일과 견준다.
"""

import json
import os
import subprocess
import sys

import django
import wagtail
from django.conf import settings

from TEST.keep_observe import FIXED_NOW, OBSERVE
from TEST.seed import BakeryTestCase

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 이 파일이 있는 저장소(기대값을 쓰는 곳)
OUT = os.environ.get("EXPECTED_OUT") or os.path.join(REPO, "data", "expected")


class DumpKeep(BakeryTestCase):
    def test_dump(self):
        app_dir = settings.BASE_DIR
        try:
            commit = subprocess.run(["git", "-C", app_dir, "rev-parse", "--short", "HEAD"], capture_output=True,
                                    text=True).stdout.strip()
        except OSError:
            commit = None
        data = {"_meta": {
            "source": "원본 출력 — keep.md 각 줄의 입력에 원본이 낸 값",
            "app_dir": os.path.basename(os.path.normpath(app_dir)),
            "app_commit": commit,
            "python_wagtail_django": [sys.version.split()[0], wagtail.__version__, django.get_version()],
            "fixed_now": FIXED_NOW.isoformat(),
        }}
        for key, observe in OBSERVE.items():
            data[key] = observe(self.client)
        os.makedirs(OUT, exist_ok=True)
        name = os.environ.get("EXPECTED_NAME", "keep.json")
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
