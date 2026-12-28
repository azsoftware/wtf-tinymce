from types import MappingProxyType

from wtforms import TextAreaField

from .widgets import DEFAULT_SCRIPT_URL, TinyMce


class TinyMceField(TextAreaField):
    """
    Rich text field using TinyMCE.

    Submitted HTML is stored as sent. Sanitize it with WTForms filters, e.g. ``filters=[nh3.clean]``.
    """

    widget = TinyMce()
    script_url = DEFAULT_SCRIPT_URL
    #: App-wide TinyMCE options; set them in a subclass. Field ``tinymce_options`` override them key by key.
    #: Read-only here, so the defaults can't be changed for every field by accident.
    default_tinymce_options = MappingProxyType({})

    def __init__(self, label=None, validators=None, *, tinymce_options=None, script_url=None, **kwargs):
        super().__init__(label, validators, **kwargs)

        if script_url is not None:
            self.script_url = script_url

        # A new top-level dict (a shallow merge): adding or replacing keys never touches the class
        # defaults or the caller's dict.
        self.tinymce_options = {**self.default_tinymce_options, **(tinymce_options or {})}

    def process_data(self, value):
        # WTForms runs filters even when there is no value; give them "" instead of None,
        # so string filters such as nh3.clean are safe on a GET or with an empty object.
        super().process_data("" if value is None else value)
