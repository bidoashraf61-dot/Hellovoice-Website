import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT / "build"))


@pytest.fixture(scope="session")
def built_site() -> pathlib.Path:
    """Run the real build once per test session and hand back site/."""
    subprocess.run([sys.executable, str(ROOT / "build" / "clone.py")],
                   check=True, capture_output=True)
    return SITE


def page(site: pathlib.Path, rel: str) -> str:
    return (site / rel).read_text(encoding="utf-8")
