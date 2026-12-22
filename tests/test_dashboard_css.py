"""Dashboard surface coverage: every className used in App.jsx must have
a matching rule in frontend/src/dashboard.css, so the single unified
surface cannot regress to unstyled divs."""

import os
import re

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_JSX = os.path.join(REPO_ROOT, "frontend", "src", "App.jsx")
DASHBOARD_CSS = os.path.join(REPO_ROOT, "frontend", "src", "dashboard.css")
MAIN_JSX = os.path.join(REPO_ROOT, "frontend", "src", "main.jsx")
INDEX_CSS = os.path.join(REPO_ROOT, "frontend", "src", "index.css")


def _used_classes():
    with open(APP_JSX, "r", encoding="utf-8") as f:
        source = f.read()
    tokens = set()
    for match in re.findall(r'className="([^"]+)"', source):
        tokens.update(match.split())
    return tokens


def _defined_classes():
    with open(DASHBOARD_CSS, "r", encoding="utf-8") as f:
        css = f.read()
    return set(re.findall(r"\.([a-zA-Z][\w-]*)", css))


def test_dashboard_css_exists():
    assert os.path.isfile(DASHBOARD_CSS)


def test_app_imports_dashboard_css():
    with open(APP_JSX, "r", encoding="utf-8") as f:
        source = f.read()
    assert "./dashboard.css" in source


def test_every_used_class_has_a_rule():
    missing = sorted(_used_classes() - _defined_classes())
    assert not missing, f"dashboard.css lacks rules for: {missing}"


def test_single_responsive_breakpoint():
    with open(DASHBOARD_CSS, "r", encoding="utf-8") as f:
        css = f.read()
    assert "@media (max-width: 1024px)" in css
    assert ".dashboard-grid" in css


def test_main_imports_index_css():
    """dashboard.css vars resolve only when main.jsx loads index.css."""
    with open(MAIN_JSX, "r", encoding="utf-8") as f:
        source = f.read()
    assert "./index.css" in source


def test_text_muted_defined():
    """--text-muted is used by App.jsx inline styles, so it must exist."""
    with open(INDEX_CSS, "r", encoding="utf-8") as f:
        css = f.read()
    assert "--text-muted" in css


def test_h1_has_own_line_height():
    """h1 must set its own line-height: :root uses a percentage line-height
    whose computed px value is inherited, so 56px h1 lines overlap."""
    with open(INDEX_CSS, "r", encoding="utf-8") as f:
        css = f.read()
    block = re.search(r"h1\s*\{(.*?)\}", css, re.DOTALL).group(1)
    assert "line-height" in block
