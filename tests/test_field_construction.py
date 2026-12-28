import inspect

import pytest
from wtforms import Form
from wtforms.fields import Field

from wtf_tinymce import TinyMceField

WTFORMS_FIELD_ARGS = inspect.signature(Field.__init__).parameters


def test_field_without_label_gets_the_wtforms_default_label():
    class ArticleForm(Form):
        body = TinyMceField()

    assert ArticleForm().body.label.text == "Body"


def test_only_label_and_validators_can_be_passed_positionally():
    class ArticleForm(Form):
        body = TinyMceField("Body", None, ())  # a valid WTForms `filters` value

    with pytest.raises(TypeError, match="positional"):
        ArticleForm()


@pytest.mark.skipif("render_kw" not in WTFORMS_FIELD_ARGS, reason="render_kw needs WTForms 2.1+")
def test_render_kw_is_forwarded_to_wtforms():
    class ArticleForm(Form):
        body = TinyMceField("Body", render_kw={"rows": 5})

    assert 'rows="5"' in ArticleForm().body()


@pytest.mark.skipif("name" not in WTFORMS_FIELD_ARGS, reason="name needs WTForms 3.0+")
def test_name_is_forwarded_to_wtforms():
    class ArticleForm(Form):
        body = TinyMceField("Body", name="content")

    assert 'name="content"' in ArticleForm().body()
