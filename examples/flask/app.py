"""wtf-tinymce example: two forms, three TinyMCE fields, one TinyMCE load.

Run from this directory:

    uv run flask --app app run --debug

then open http://127.0.0.1:5000/.
"""

import nh3
from flask import Flask, render_template_string, request
from wtforms import Form

from wtf_tinymce import TinyMceField

app = Flask(__name__)


class RichTextField(TinyMceField):
    """App-wide defaults, shared by every rich-text field in this app."""

    default_tinymce_options = {
        # TinyMCE 8 needs a license key; "gpl" declares use under the GPL.
        "license_key": "gpl",
        "menubar": False,
    }


class ArticleForm(Form):
    body = RichTextField(
        "Body",
        tinymce_options={
            "plugins": "link lists code",
            "toolbar": "undo redo | blocks | bold italic | bullist numlist | link | code",
        },
        # The library stores HTML as sent; sanitize it before storing or displaying it.
        filters=[nh3.clean],
    )
    summary = RichTextField(
        "Summary",
        tinymce_options={"toolbar": "bold italic", "height": 160, "statusbar": False},
        filters=[nh3.clean],
    )


class CommentForm(Form):
    text = RichTextField("Comment", tinymce_options={"toolbar": "bold italic", "height": 200}, filters=[nh3.clean])


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>wtf-tinymce example</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }
    form { margin-bottom: 2.5rem; }
    label { display: block; margin: 1rem 0 .4rem; font-weight: 600; }
    pre { background: #f4f4f5; padding: .75rem; white-space: pre-wrap; }
  </style>
</head>
<body>
  <h1>wtf-tinymce example</h1>

  <h2>Article</h2>
  <form method="post">
    <input type="hidden" name="form" value="article">
    {{ article.body.label }} {{ article.body() }}
    {{ article.summary.label }} {{ article.summary() }}
    <p><button id="article-submit" type="submit">Save article</button></p>
  </form>

  <h2>Comment</h2>
  <form method="post">
    <input type="hidden" name="form" value="comment">
    {{ comment.text.label }} {{ comment.text() }}
    <p><button id="comment-submit" type="submit">Post comment</button></p>
  </form>

  {% if sanitized %}
    <h2>Submitted HTML after sanitizing (what you would store)</h2>
    {% for field in sanitized %}
      <h3>{{ field.label.text }}</h3>
      <pre id="sanitized-{{ field.id }}">{{ field.data }}</pre>
    {% endfor %}
  {% endif %}
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
def index():
    posted_form = request.form.get("form") if request.method == "POST" else None
    # Prefixes keep field ids unique on the page; TinyMCE needs that to start each editor.
    article = ArticleForm(request.form if posted_form == "article" else None, prefix="article")
    comment = CommentForm(request.form if posted_form == "comment" else None, prefix="comment")

    sanitized = []
    if posted_form == "article" and article.validate():
        sanitized = [article.body, article.summary]
    elif posted_form == "comment" and comment.validate():
        sanitized = [comment.text]

    return render_template_string(PAGE, article=article, comment=comment, sanitized=sanitized)
