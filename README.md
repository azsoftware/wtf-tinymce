# wtf-tinymce

A [TinyMCE](https://www.tiny.cloud/tinymce/) rich-text field for [WTForms](https://wtforms.readthedocs.io/).

Rendering the field is the whole integration. The field outputs a `<textarea>` and a small script that loads TinyMCE once per page and starts the editor. You don't need a framework extension, template macro or jQuery, so it works with Flask, Django, FastAPI or anything else that renders WTForms.

- Any TinyMCE version: load it from jsDelivr (default: TinyMCE 8), your own server or Tiny Cloud.
- Any TinyMCE options: they are passed to TinyMCE as given.
- Python 3.7+ and WTForms 2.0+. WTForms is the only dependency.

## Quickstart

```sh
pip install wtf-tinymce
```

```python
from wtforms import Form
from wtf_tinymce import TinyMceField


class ArticleForm(Form):
    body = TinyMceField(
        "Body",
        tinymce_options={
            "license_key": "gpl",
            "plugins": "link lists code",
            "toolbar": "undo redo | bold italic | bullist numlist | link | code",
        },
    )
```

```jinja
<form method="post">
  {{ form.body.label }} {{ form.body() }}
  <button type="submit">Save</button>
</form>
```

**License key.** When TinyMCE 8 is loaded from jsDelivr or your own server, it disables the editor unless you set a license key. `"gpl"` declares that you use TinyMCE under its open-source license (GPLv2 or later) and comply with its terms. Otherwise use a commercial key from Tiny. Tiny Cloud authenticates with the API key in its Script URL instead. The library never sets a key for you.

**Sanitize submitted HTML.** The field stores HTML exactly as the browser sends it. See [Sanitizing](https://github.com/azsoftware/wtf-tinymce#sanitizing) before you store or display it.

## Sanitizing

**wtf-tinymce does not sanitize submitted HTML.** Anyone can post any HTML to your form, with or without the editor. You must remove unsafe markup (scripts, event handlers, `javascript:` links) before you store or display it.

Use WTForms filters with a maintained sanitizer such as [nh3](https://pypi.org/project/nh3/):

```python
import nh3
from wtf_tinymce import TinyMceField

body = TinyMceField("Body", filters=[nh3.clean], tinymce_options={"license_key": "gpl"})
```

The field's data is never `None` (a missing value becomes `""`), so string filters like `nh3.clean` are safe even when the form is rendered without submitted data.

## TinyMCE options

`tinymce_options` is handed to `tinymce.init()` as given. The library only adds `target`, which points TinyMCE at the field's textarea. Values must be JSON data, plus two extras described below: Python callables (evaluated when the field renders) and `JsCallback` (a JavaScript function on the page).

Anything in [TinyMCE's documentation](https://www.tiny.cloud/docs/tinymce/latest/) works, as long as it matches the TinyMCE version you load. TinyMCE majors rename and remove options, so options written for TinyMCE 5 may not work in TinyMCE 8.

### App-wide defaults

Subclass the field to set defaults once:

```python
from wtforms import Form
from wtf_tinymce import TinyMceField


class RichTextField(TinyMceField):
    default_tinymce_options = {"license_key": "gpl", "menubar": False}


class ArticleForm(Form):
    body = RichTextField("Body", tinymce_options={"toolbar": "bold italic | link"})
    summary = RichTextField("Summary", tinymce_options={"menubar": True})
```

A field's `tinymce_options` are merged over the class's `default_tinymce_options` key by key (a shallow merge). A key in the field's options replaces the default entirely, including nested dicts. A subclass's `default_tinymce_options` replaces its parent's; to extend the parent's, write `{**RichTextField.default_tinymce_options, "height": 300}`.

### Computed values

A Python callable in the options is called each time the field renders, and its result is used. This is useful for values that need the request context, such as Flask's `url_for`:

```python
from flask import url_for

body = RichTextField("Body", tinymce_options={"content_css": lambda: url_for("static", filename="editor.css")})
```

### JavaScript callbacks

Options such as `setup` or `file_picker_callback` take a JavaScript function. Point them at a function on the page with `JsCallback`:

```python
from wtf_tinymce import JsCallback

body = RichTextField("Body", tinymce_options={"setup": JsCallback("myApp.setupEditor")})
```

```html
<script>
  window.myApp = {
    setupEditor: function (editor) {
      editor.on("init", function () { console.log("ready", editor.id); });
    },
  };
</script>
```

`myApp.setupEditor` is looked up on `window` when TinyMCE calls it, so it can be defined later in the page. It behaves like passing the function directly: `this` is whatever TinyMCE passes (the editor, for `setup`). Names must be dotted JavaScript identifiers. No option value is ever evaluated as code: a string such as `"function () { ... }"` stays a string.

## Script URL

By default, TinyMCE 8 is loaded from jsDelivr: `https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js`. Set `script_url` to use another version or source, for every field of a subclass or per field:

```python
from wtf_tinymce import TinyMceField


class TinyMce7Field(TinyMceField):
    script_url = "https://cdn.jsdelivr.net/npm/tinymce@7/tinymce.min.js"
    # Self-hosted:  script_url = "/static/tinymce/tinymce.min.js"
    # Tiny Cloud:   script_url = "https://cdn.tiny.cloud/1/<your-api-key>/tinymce/8/tinymce.min.js"


body = TinyMceField("Body", script_url="/static/tinymce/tinymce.min.js", tinymce_options={"license_key": "gpl"})
```

A page can hold only one TinyMCE. The first Script URL on the page is loaded, and fields asking for a different one log a console warning and use the TinyMCE already loaded. If your page loads TinyMCE itself before the fields, that copy is used, and the fields' Script URLs are ignored.

## Several forms on one page

TinyMCE identifies editors by element id. It won't start a second editor on an id that's already taken. When two forms on one page have fields with the same name, give the forms a WTForms `prefix`:

```python
article = ArticleForm(request.form, prefix="article")  # ids: article-body, ...
comment = CommentForm(request.form, prefix="comment")  # ids: comment-body, ...
```

## Content Security Policy

Each field renders a small inline `<script>`. Under a strict CSP:

- Pass a nonce when rendering: `{{ form.body(script_nonce=csp_nonce) }}`. The script text is the same for every field, so you can also allow it by its sha256 hash. The hash changes between wtf-tinymce releases, and the browser's CSP error shows the value to use.
- Allow the Script URL's host in `script-src`, e.g. `https://cdn.jsdelivr.net`. The loader adds TinyMCE as a `<script>` element, and TinyMCE loads its plugins from the same place.
- TinyMCE also loads its skin CSS from there. If you restrict styles, see [TinyMCE's CSP guide](https://www.tiny.cloud/docs/tinymce/latest/tinymce-and-csp/).

## Example

[`examples/flask`](https://github.com/azsoftware/wtf-tinymce/tree/master/examples/flask) is a complete Flask app: two forms with three editors, a shared subclass, and nh3 sanitizing. It also includes a Playwright browser test.

## Upgrading from 0.1.x

1.0 is a rewrite. The integration is now just rendering the field.

- **Remove the Flask setup.** `from wtf_tinymce import wtf_tinymce`, `wtf_tinymce.init_app(app)` and the `wtf_tinymce/editor.html` macro (`init_wtf_tinymce`) are gone. Delete them; `{{ form.body() }}` now loads and starts TinyMCE. Flask and Flask-WTF are no longer dependencies.
- **No jQuery, no bundled TinyMCE.** Your pages no longer need jQuery. The bundled TinyMCE 4.4 and its jQuery plugin are gone; TinyMCE 8 is loaded from jsDelivr by default (see [Script URL](https://github.com/azsoftware/wtf-tinymce#script-url)).
- **Add a license key.** TinyMCE 8 needs `"license_key"` in your options (see [Quickstart](https://github.com/azsoftware/wtf-tinymce#quickstart)).
- **Sanitizing moved to you.** The `sanitize`, `sanitize_tags`, `sanitize_attributes`, `linkify` and `nofollow` arguments and the bleach dependency are gone. Use `filters=[nh3.clean]` (see [Sanitizing](https://github.com/azsoftware/wtf-tinymce#sanitizing)).
- **`content_css` is an ordinary option.** Put it in `tinymce_options`. A callable still works (see [Computed values](https://github.com/azsoftware/wtf-tinymce#computed-values)).
- **Removed arguments raise `TypeError`.** Passing `sanitize`, `linkify`, `content_css` or another removed argument fails when the form is created (not when the class is defined), so check every form.
- **No default options.** The old defaults are gone, and TinyMCE's own defaults apply. To keep the 0.1.x look, copy what you need into `tinymce_options` or `default_tinymce_options`. The old defaults were `plugins: "autolink link lists paste searchreplace code"` (drop `paste` on TinyMCE 6+), a toolbar with `styleselect` (now `styles`), `width: "100%"`, `height: "400"`, `min_height: "100"`, `statusbar: false`, `menubar: false` and `resize: true`.
- **Options are no longer filtered.** 0.1.x silently dropped `setup`, `content_css` and `script_url` from `tinymce_options`. Now everything you pass reaches TinyMCE.
- **Callbacks need `JsCallback`.** Strings containing `function` are no longer emitted as JavaScript. Replace `{"file_picker_callback": "function (cb, value, meta) {...}"}` with a function on the page and `{"file_picker_callback": JsCallback("myApp.pickFile")}`.
- **CSS hooks changed.** The `active` class that 0.1.x toggled on the editor container on focus and blur is gone (TinyMCE styles focus itself). The textarea now keeps its `richtext` class.
- **Keyword-only arguments.** Only `label` and `validators` can be passed positionally. Pass everything else by name.
- **Default label.** A field without a label now gets the label WTForms generates from its name ("Body"), not an empty one.
- **Data is never `None`.** Without a value, `field.data` is `""`.
- **Imports.** Use `from wtf_tinymce import TinyMceField, TinyMce, JsCallback`. The old `wtf_tinymce.forms.fields` and `wtf_tinymce.forms.widgets` paths still work.
- **Version.** `wtf_tinymce._version` / `__version_info__` are gone; use `importlib.metadata.version("wtf-tinymce")`.
- **License: MIT.** wtf-tinymce 1.0 is MIT-licensed (0.1.x was GPL-3.0).
- **Python 3.7 or newer.** On Python 3.7, pip installs the wheel. Building from the source distribution needs Python 3.8 or newer. Older Pythons keep getting 0.1.4.

## License

MIT. See [LICENSE](https://github.com/azsoftware/wtf-tinymce/blob/master/LICENSE). Versions before 1.0 were released under GPL-3.0.

This covers wtf-tinymce only. TinyMCE itself is licensed separately by Tiny: under the GPL (`"license_key": "gpl"`) or a commercial license.
