import bleach
from wtforms import TextAreaField

from .widgets import TinyMce

# Default tags and attributes to allow in HTML sanitization
SANITIZE_TAGS = [
    "p",
    "br",
    "strong",
    "em",
    "sup",
    "sub",
    "h3",
    "h4",
    "h5",
    "h6",
    "ul",
    "ol",
    "li",
    "a",
    "blockquote",
    "code",
]
SANITIZE_ATTRIBUTES = {"a": ["href", "title", "target"]}


class TinyMceField(TextAreaField):
    """
    Rich text field using TinyMCE.
    """

    widget = TinyMce()

    def __init__(
        self,
        label=None,
        validators=None,
        *,
        linkify=True,
        nofollow=True,
        tinymce_options=None,
        sanitize=False,
        sanitize_tags=None,
        sanitize_attributes=None,
        **kwargs,
    ):
        super().__init__(label, validators, **kwargs)

        # Copy so later edits to the caller's dict don't leak into the field.
        self.tinymce_options = dict(tinymce_options or {})

        if sanitize_tags is None:
            sanitize_tags = SANITIZE_TAGS
        if sanitize_attributes is None:
            sanitize_attributes = SANITIZE_ATTRIBUTES

        self.linkify = linkify
        self.nofollow = nofollow

        self.sanitize = sanitize
        self.sanitize_tags = sanitize_tags
        self.sanitize_attributes = sanitize_attributes

    def process_formdata(self, value_list):
        super().process_formdata(value_list)
        # Sanitize data
        if self.sanitize:
            self.data = bleach.clean(self.data, tags=self.sanitize_tags, attributes=self.sanitize_attributes)

        if self.linkify and self.data:
            if self.nofollow:
                self.data = bleach.linkify(self.data)
            else:
                self.data = bleach.linkify(self.data, callbacks=[])
