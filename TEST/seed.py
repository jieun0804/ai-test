"""테스트 DB에 예제 데이터(원본 fixture)를 올린다.

`load_initial_data` 명령이 작업본 DB에 하는 일을 테스트 DB에 한다. 테스트는 `bakerydemo/base/fixtures/bakerydemo.json`의
2019년 예제 데이터(페이지 30개 · 그림 37개)를 기준 데이터로 쓴다. 작업본 DB(`bakerydemodb`)와 `bakerydemo/media`는 건드리지 않는다.
"""

import os
import shutil
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

# Wagtail 2.x(`wagtail.core`)와 3.0 이상(`wagtail`) 둘 다에서 읽힌다 — 판을 올려도 이 파일은 그대로 쓴다.
try:
    from wagtail.models import Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Page, Site

FIXTURES = os.path.join(settings.PROJECT_DIR, "base", "fixtures")
_media = {}


def media_root():
    """fixture 그림을 임시 폴더에 한 번만 복사한다(화면이 그림 크기 변환본을 만들어도 실제 media 폴더가 안 바뀐다)."""
    if "root" not in _media:
        root = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        shutil.copytree(os.path.join(FIXTURES, "media", "original_images"), os.path.join(root, "original_images"))
        _media["root"] = root
    return _media["root"]


def load_bakery():
    # Wagtail이 설치할 때 만드는 기본 사이트·페이지를 지우고 예제 데이터를 올린다(load_initial_data와 같다).
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", os.path.join(FIXTURES, "bakerydemo.json"), verbosity=0)
    call_command("update_index", verbosity=0)


@override_settings(MEDIA_ROOT=media_root())
class BakeryTestCase(TestCase):
    """예제 데이터가 올라간 테스트 DB 위에서 도는 모든 테스트의 부모. 테스트 클래스마다 데이터를 한 번 올린다."""

    @classmethod
    def setUpTestData(cls):
        load_bakery()
