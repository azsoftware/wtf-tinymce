from wtforms import Form

from wtf_tinymce.forms.fields import TinyMceField


class DummyPostData(dict):
    """Minimal stand-in for a request's form data (WTForms only needs ``getlist``)."""

    def getlist(self, key):
        return [self[key]]


class ArticleForm(Form):
    body = TinyMceField("Body")


def test_field_renders_as_textarea():
    html = ArticleForm().body()

    assert html.startswith("<textarea")
    assert 'id="body"' in html
    assert 'name="body"' in html
    assert "richtext" in html  # CSS class the widget adds for styling/hooks


def test_field_processes_submitted_data():
    form = ArticleForm(DummyPostData(body="<p>Hello</p>"))

    assert form.validate()
    assert form.body.data == "<p>Hello</p>"
