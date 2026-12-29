import json

from rendering import render

from wtf_tinymce import TinyMceField

TINYMCE_8_ON_JSDELIVR = "https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js"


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


def test_script_nonce_goes_on_the_script_tag_only():
    rendered = render(TinyMceField("Body"), script_nonce="abc123")

    assert rendered.script_attrs == {"nonce": "abc123"}
    assert "nonce" not in rendered.textarea
    assert "script_nonce" not in rendered.textarea


def test_script_tag_has_no_attributes_without_a_nonce():
    rendered = render(TinyMceField("Body"))

    assert rendered.script_attrs == {}


def test_script_nonce_is_escaped_and_may_be_any_value():
    assert render(TinyMceField("Body"), script_nonce='a"b').script_attrs == {"nonce": 'a"b'}
    assert render(TinyMceField("Body"), script_nonce=12345).script_attrs == {"nonce": "12345"}
