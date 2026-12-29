import json

from rendering import render

from wtf_tinymce import TinyMceField

TINYMCE_7_ON_JSDELIVR = "https://cdn.jsdelivr.net/npm/tinymce@7/tinymce.min.js"


def rendered_options(field):
    return json.loads(render(field).textarea["data-tinymce-options"])


def test_field_can_load_tinymce_from_its_own_script_url():
    rendered = render(TinyMceField("Body", script_url=TINYMCE_7_ON_JSDELIVR))

    assert rendered.textarea["data-tinymce-script-url"] == TINYMCE_7_ON_JSDELIVR


APP_DEFAULTS = {"license_key": "gpl", "menubar": False, "mobile": {"menubar": True}}


class AppTinyMceField(TinyMceField):
    script_url = TINYMCE_7_ON_JSDELIVR
    default_tinymce_options = dict(APP_DEFAULTS)


def test_subclass_sets_app_wide_script_url():
    rendered = render(AppTinyMceField("Body"))

    assert rendered.textarea["data-tinymce-script-url"] == TINYMCE_7_ON_JSDELIVR


def test_field_options_are_merged_over_subclass_defaults_shallowly():
    field = AppTinyMceField("Body", tinymce_options={"menubar": True, "mobile": {"toolbar": "bold"}})

    options = rendered_options(field)

    assert options == {"license_key": "gpl", "menubar": True, "mobile": {"toolbar": "bold"}}


def test_field_options_do_not_modify_the_subclass_defaults():
    render(AppTinyMceField("Body", tinymce_options={"menubar": True, "plugins": "code"}))

    assert AppTinyMceField.default_tinymce_options == APP_DEFAULTS
    assert rendered_options(AppTinyMceField("Body"))["menubar"] is False


def test_field_script_url_overrides_the_subclass_script_url():
    rendered = render(AppTinyMceField("Body", script_url="/static/tinymce/tinymce.min.js"))

    assert rendered.textarea["data-tinymce-script-url"] == "/static/tinymce/tinymce.min.js"
