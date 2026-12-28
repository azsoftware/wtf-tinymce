import json
from html.parser import HTMLParser

from wtforms import Form

from wtf_tinymce import TinyMceField

TINYMCE_8_ON_JSDELIVR = "https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js"


class RenderedField(HTMLParser):
    """Parses a rendered field into its textarea attributes and the tags that follow."""

    def __init__(self, html):
        super().__init__()
        self.textarea = None
        self.script = ""
        self.tags = []
        self.feed(str(html))

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "textarea":
            self.textarea = dict(attrs)

    def handle_data(self, data):
        if self.tags and self.tags[-1] == "script":
            self.script += data


def render(field):
    class ArticleForm(Form):
        body = field

    return RenderedField(ArticleForm().body())


def test_textarea_points_at_tinymce_8_on_jsdelivr_by_default():
    rendered = render(TinyMceField("Body"))

    assert rendered.textarea["data-tinymce-script-url"] == TINYMCE_8_ON_JSDELIVR


def test_tinymce_options_are_passed_through_unchanged():
    options = {"license_key": "gpl", "toolbar": "bold italic", "menubar": True, "height": 300, "plugins": "link lists"}

    rendered = render(TinyMceField("Body", tinymce_options=options))

    assert json.loads(rendered.textarea["data-tinymce-options"]) == options


def test_no_tinymce_options_are_added_when_none_are_given():
    rendered = render(TinyMceField("Body"))

    assert json.loads(rendered.textarea["data-tinymce-options"]) == {}


def test_field_renders_a_textarea_followed_by_the_loader_script():
    rendered = render(TinyMceField("Body"))

    assert rendered.tags == ["textarea", "script"]
    # The loader reads its settings from the textarea's data attributes and starts TinyMCE.
    assert "data-tinymce-options" in rendered.script
    assert "tinymce.init" in rendered.script


def test_textarea_keeps_the_richtext_css_class():
    rendered = render(TinyMceField("Body"))

    assert rendered.textarea["class"] == "richtext"
