"""End-to-end check of the example app in a real browser.

Opt-in. Run from examples/flask:  uv run --group e2e pytest --e2e
Needs Google Chrome (or set PLAYWRIGHT_CHANNEL="" to use Playwright's own Chromium)
and network access to jsDelivr.
"""

import os
import threading
from urllib.parse import urlparse

import pytest

pytestmark = pytest.mark.e2e

EDITOR_IDS = ["article-body", "article-summary", "comment-text"]
TINYMCE_8_ON_JSDELIVR = "https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js"


@pytest.fixture(scope="module")
def base_url():
    # Imported here, so the tests skip (instead of failing to collect) where the example isn't installed.
    pytest.importorskip("flask")
    from app import app
    from werkzeug.serving import make_server

    server = make_server("127.0.0.1", 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()
    thread.join()


@pytest.fixture(scope="module")
def browser():
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get("PLAYWRIGHT_CHANNEL", "chrome") or None)
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    page = browser.new_page()
    yield page
    page.close()


def open_example(page, base_url):
    """Open the example page and wait until every editor has started."""
    page.goto(base_url)
    page.wait_for_function(
        "ids => window.tinymce && ids.every(id => tinymce.get(id) && tinymce.get(id).initialized)",
        arg=EDITOR_IDS,
    )


def test_tinymce_8_is_loaded_from_jsdelivr_once_for_all_editors(page, base_url):
    script_requests = []

    def record_tinymce_request(request):
        if urlparse(request.url).path.endswith("/tinymce.min.js"):
            script_requests.append(request.url)

    page.on("request", record_tinymce_request)

    open_example(page, base_url)

    assert script_requests == [TINYMCE_8_ON_JSDELIVR]
    assert page.locator('script[src*="tinymce.min.js"]').count() == 1


def test_every_editor_starts(page, base_url):
    open_example(page, base_url)

    assert page.locator(".tox-tinymce").count() == len(EDITOR_IDS)


def test_no_editor_is_read_only(page, base_url):
    open_example(page, base_url)

    read_only = page.evaluate("ids => ids.map(id => tinymce.get(id).mode.isReadOnly())", EDITOR_IDS)

    assert read_only == [False] * len(EDITOR_IDS)


def test_submitting_the_editor_shows_the_sanitized_html(page, base_url):
    open_example(page, base_url)
    page.evaluate("tinymce.get('article-body').setContent('<p>Hello <strong>world</strong></p>')")

    page.click("#article-submit")

    assert "<p>Hello <strong>world</strong></p>" in page.text_content("#sanitized-article-body")


def test_html_posted_around_the_editor_is_sanitized_by_the_server(page, base_url):
    # An attacker doesn't need the editor: post raw HTML straight from the textarea.
    open_example(page, base_url)
    page.evaluate("tinymce.get('article-body').remove()")
    page.fill("#article-body", '<p>Hi</p><script>alert("x")</script>')

    page.click("#article-submit")

    sanitized = page.text_content("#sanitized-article-body")
    assert "<p>Hi</p>" in sanitized
    assert "<script" not in sanitized
