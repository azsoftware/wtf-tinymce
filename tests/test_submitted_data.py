import nh3
from wtforms import Form

from wtf_tinymce import TinyMceField


class DummyPostData(dict):
    """Minimal stand-in for a request's form data (WTForms only needs ``getlist``)."""

    def getlist(self, key):
        return [self[key]]


def submitted_data(field, html):
    class ArticleForm(Form):
        body = field

    return ArticleForm(DummyPostData(body=html)).body.data


def test_submitted_html_is_stored_unchanged_without_filters():
    html = '<p>See http://example.com</p><script>alert("x")</script>'

    assert submitted_data(TinyMceField("Body"), html) == html


def test_nh3_filter_strips_scripts_from_submitted_html():
    html = '<p>Hello</p><script>alert("x")</script>'

    data = submitted_data(TinyMceField("Body", filters=[nh3.clean]), html)

    assert "<script" not in data
    assert "<p>Hello</p>" in data


def test_nh3_filter_is_safe_when_there_is_no_submitted_data():
    class ArticleForm(Form):
        body = TinyMceField("Body", filters=[nh3.clean])

    assert ArticleForm().body.data == ""


def test_nh3_filter_is_safe_when_the_object_value_is_none():
    class Article:
        body = None

    class ArticleForm(Form):
        body = TinyMceField("Body", filters=[nh3.clean])

    assert ArticleForm(obj=Article()).body.data == ""
