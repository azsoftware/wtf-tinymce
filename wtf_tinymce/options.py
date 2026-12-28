import json
import re

# Key the loader script recognises as "look up this function by name on the page".
CALLBACK_MARKER = "__wtf_tinymce_callback__"

_JS_NAME = re.compile(r"^[A-Za-z_$][\w$]*(\.[A-Za-z_$][\w$]*)*$")


class JsCallback:
    """A TinyMCE option value naming a JavaScript function on the page, e.g. ``JsCallback("myApp.setup")``."""

    def __init__(self, name):
        if not _JS_NAME.match(name):
            raise ValueError(f"JsCallback needs a dotted JavaScript name like 'myApp.setup', got {name!r}")
        self.name = name

    def __repr__(self):
        return f"JsCallback({self.name!r})"


def _to_json_data(value):
    """Turn TinyMCE options into plain JSON data: callbacks become markers, callables are evaluated."""
    if isinstance(value, JsCallback):
        return {CALLBACK_MARKER: value.name}
    if isinstance(value, dict):
        if CALLBACK_MARKER in value:
            raise ValueError(f"{CALLBACK_MARKER!r} is reserved for JsCallback; use JsCallback(...) instead")
        return {key: _to_json_data(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_json_data(item) for item in value]
    if callable(value) and not isinstance(value, type):
        # Computed at render time, e.g. a URL that needs the request context.
        return _to_json_data(value())
    return value


def encode_options(options):
    """Encode TinyMCE options as JSON for the loader script."""
    return json.dumps(_to_json_data(options))
