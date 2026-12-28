"""Helpers for rendering a TinyMceField inside a form and inspecting the HTML."""

from html.parser import HTMLParser

from wtforms import Form


class RenderedField(HTMLParser):
    """Parses a rendered field into its textarea attributes and the tags that follow."""

    def __init__(self, html):
        super().__init__()
        self.textarea = None
        self.script_attrs = None
        self.script = ""
        self.tags = []
        self.html = str(html)
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "textarea":
            self.textarea = dict(attrs)
        elif tag == "script":
            self.script_attrs = dict(attrs)

    def handle_data(self, data):
        if self.tags and self.tags[-1] == "script":
            self.script += data


def render(field, **render_kw):
    class ArticleForm(Form):
        body = field

    return RenderedField(ArticleForm().body(**render_kw))
