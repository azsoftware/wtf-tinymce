import wtf_tinymce
from wtf_tinymce.forms.fields import TinyMceField as TinyMceFieldFromSubmodule
from wtf_tinymce.forms.widgets import TinyMce as TinyMceFromSubmodule


def test_field_and_widget_are_importable_from_the_package():
    assert wtf_tinymce.TinyMceField is TinyMceFieldFromSubmodule
    assert wtf_tinymce.TinyMce is TinyMceFromSubmodule
