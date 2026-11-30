"""Tests for the web app's input-validation helpers."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

flask_sqlalchemy = pytest.importorskip("flask_sqlalchemy")


@pytest.fixture(scope="module")
def app_module(tmp_path_factory):
    # Import the app inside a temp working dir so no real DB / chain is touched
    workdir = tmp_path_factory.mktemp("app")
    old = os.getcwd()
    os.chdir(workdir)
    os.makedirs("fingerprints", exist_ok=True)
    import app as app_module  # noqa: E402
    yield app_module
    os.chdir(old)


@pytest.mark.parametrize("path", [
    "../../etc/passwd",
    "/etc/passwd",
    "fingerprints/../../secret.png",
    "fingerprints/not_an_image.txt",
    "",
    None,
])
def test_rejects_unsafe_paths(app_module, path):
    assert not app_module.is_safe_image_path(path)


def test_accepts_images_in_allowed_folders(app_module):
    assert app_module.is_safe_image_path("fingerprints/fingerprint_0001.png")
    assert app_module.is_safe_image_path("output/embedded_data_x.png")


def test_derived_secret_is_deterministic_and_complex(app_module):
    s1 = app_module._derive_short_secret("abc")
    assert s1 == app_module._derive_short_secret("abc")
    assert len(s1) == 8
    assert any(c.isupper() for c in s1)
    assert any(c.islower() for c in s1)
    assert any(c in "@#$%!?&*" for c in s1)
