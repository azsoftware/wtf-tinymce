import json

import pytest
from rendering import render

from wtf_tinymce import JsCallback, TinyMceField

CALLBACK_MARKER = "__wtf_tinymce_callback__"


def rendered_options(field):
    return json.loads(render(field).textarea["data-tinymce-options"])


def test_js_callback_is_sent_as_a_callback_reference():
    options = rendered_options(TinyMceField("Body", tinymce_options={"setup": JsCallback("myApp.setupEditor")}))

    assert options["setup"] == {CALLBACK_MARKER: "myApp.setupEditor"}


def test_string_mentioning_function_stays_a_plain_string():
    text = "function (editor) { alert(1) }"

    options = rendered_options(TinyMceField("Body", tinymce_options={"placeholder": text}))

    assert options["placeholder"] == text


def test_callable_value_is_evaluated_each_time_the_field_renders():
    calls = []

    def content_css():
        calls.append(1)
        return f"/static/editor.css?v={len(calls)}"

    field = TinyMceField("Body", tinymce_options={"content_css": content_css})

    assert rendered_options(field)["content_css"] == "/static/editor.css?v=1"
    assert rendered_options(field)["content_css"] == "/static/editor.css?v=2"


def test_option_values_cannot_break_out_of_the_markup():
    nasty = {"placeholder": "</script><script>alert(1)</script>", "comment": "<!-- x", "separator": "a\u2028b"}

    rendered = render(TinyMceField("Body", tinymce_options=nasty))

    assert rendered.html.count("</script>") == 1
    assert "<!--" not in rendered.html
    assert rendered.tags == ["textarea", "script"]
    assert json.loads(rendered.textarea["data-tinymce-options"]) == nasty


def test_js_callback_rejects_names_that_are_not_dotted_javascript_identifiers():
    with pytest.raises(ValueError):
        JsCallback("alert(1)")


def test_callables_and_callbacks_nested_in_lists_and_dicts_are_encoded():
    options = rendered_options(
        TinyMceField(
            "Body",
            tinymce_options={"style_formats": [{"title": lambda: "Computed", "onclick": JsCallback("app.click")}]},
        )
    )

    assert options["style_formats"] == [{"title": "Computed", "onclick": {CALLBACK_MARKER: "app.click"}}]


def test_plain_data_cannot_pose_as_a_callback():
    field = TinyMceField("Body", tinymce_options={"setup": {CALLBACK_MARKER: "eval"}})

    with pytest.raises(ValueError):
        render(field)
