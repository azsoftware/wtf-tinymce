from wtforms import TextAreaField

from .widgets import TinyMce


class TinyMceField(TextAreaField):
    """
    Rich text field using TinyMCE.

    Submitted HTML is stored as sent. Sanitize it with WTForms filters, e.g. ``filters=[nh3.clean]``.
    """

    widget = TinyMce()

    def __init__(self, label=None, validators=None, *, tinymce_options=None, **kwargs):
        super().__init__(label, validators, **kwargs)

        # Copy so later edits to the caller's dict don't leak into the field.
        self.tinymce_options = dict(tinymce_options or {})
