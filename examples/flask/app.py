"""Minimal wtf-tinymce example.

Run from this directory:

    uv run flask --app app run --debug

then open http://127.0.0.1:5000/.
"""

from flask import Flask, render_template_string, request
from markupsafe import escape
from wtforms import Form

from wtf_tinymce import TinyMceField

app = Flask(__name__)


class ArticleForm(Form):
    body = TinyMceField(
        "Body",
        tinymce_options={
            # TinyMCE 8 needs a license key; "gpl" declares use under the GPL.
            "license_key": "gpl",
            "plugins": "link lists code",
            "toolbar": "undo redo | bold italic | bullist numlist | link | code",
        },
    )


PAGE = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>wtf-tinymce example</title></head>
<body>
  <h1>wtf-tinymce example</h1>
  <form method="post">
    {{ form.body.label }}
    {{ form.body() }}
    <button type="submit">Submit</button>
  </form>
  {% if submitted is not none %}
    <h2>Submitted HTML</h2>
    <pre>{{ submitted }}</pre>
  {% endif %}
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
def index():
    form = ArticleForm(request.form)
    submitted = escape(form.body.data) if request.method == "POST" else None
    return render_template_string(PAGE, form=form, submitted=submitted)
