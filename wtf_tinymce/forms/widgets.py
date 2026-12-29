import json
from html import escape

from wtforms.widgets import TextArea

from ..options import CALLBACK_MARKER, encode_options

DEFAULT_SCRIPT_URL = "https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js"

# Identical for every field, so a strict Content-Security-Policy can allow it by hash.
# It reads its settings from the textarea rendered just before it, turns callback markers
# into functions (looked up by name on `window` when called), loads the Script URL once
# per page (or reuses an already loaded TinyMCE), then initializes the editor.
LOADER_JS = """
(function (textarea) {
  var MARKER = CALLBACK_MARKER;
  var JS_NAME = /^[A-Za-z_$][\\w$]*(\\.[A-Za-z_$][\\w$]*)*$/;
  function callbackNamed(name) {
    if (typeof name !== "string" || !JS_NAME.test(name)) { throw new Error("wtf-tinymce: invalid callback name"); }
    // Looked up when called, so the function may be defined later in the page.
    return function () {
      var path = name.split("."), fn = window;
      for (var i = 0; i < path.length && fn != null; i++) { fn = fn[path[i]]; }
      if (typeof fn !== "function") { throw new Error("wtf-tinymce: " + name + " is not a function"); }
      return fn.apply(this, arguments);
    };
  }
  function resolveCallbacks(value) {
    if (Array.isArray(value)) { return value.map(resolveCallbacks); }
    if (value !== null && typeof value === "object") {
      var keys = Object.keys(value);
      if (keys.length === 1 && keys[0] === MARKER) { return callbackNamed(value[MARKER]); }
      var resolved = {};
      keys.forEach(function (key) {
        // defineProperty, so a "__proto__" key stays data instead of replacing the prototype.
        Object.defineProperty(resolved, key, {
          value: resolveCallbacks(value[key]), enumerable: true, writable: true, configurable: true
        });
      });
      return resolved;
    }
    return value;
  }
  var url = textarea.getAttribute("data-tinymce-script-url");
  var options = resolveCallbacks(JSON.parse(textarea.getAttribute("data-tinymce-options")));
  var loader = window.__wtfTinyMce || (window.__wtfTinyMce = {});
  if (!loader.ready) {
    // If the page already provides TinyMCE, use it and ignore every field's Script URL.
    loader.url = window.tinymce ? null : url;
    loader.ready = window.tinymce ? Promise.resolve() : new Promise(function (resolve, reject) {
      var script = document.createElement("script");
      script.src = url;
      // Tiny Cloud checks API keys against the referrer origin.
      script.referrerPolicy = "origin";
      script.onload = resolve;
      script.onerror = function () { reject(new Error("wtf-tinymce: failed to load " + url)); };
      document.head.appendChild(script);
    });
  } else if (loader.url && url !== loader.url) {
    // Only one TinyMCE can live on a page: the Script URL loaded first wins.
    console.warn("wtf-tinymce: TinyMCE is already loaded from " + loader.url + "; ignoring " + url);
  }
  loader.ready.then(function () {
    options.target = textarea;
    window.tinymce.init(options);
  }, function (error) {
    console.error(error);
  });
})(document.currentScript.previousElementSibling);
""".replace("CALLBACK_MARKER", json.dumps(CALLBACK_MARKER))


class TinyMce(TextArea):
    """
    Rich text widget with Tiny MCE.
    """

    def __call__(self, field, script_nonce=None, **kwargs):
        c = kwargs.pop("class", "") or kwargs.pop("class_", "")
        if c:
            kwargs["class"] = f"richtext {c}"
        else:
            kwargs["class"] = "richtext"
        kwargs["data-tinymce-script-url"] = getattr(field, "script_url", DEFAULT_SCRIPT_URL)
        kwargs["data-tinymce-options"] = encode_options(getattr(field, "tinymce_options", {}))

        textarea = super().__call__(field, **kwargs)
        nonce = f' nonce="{escape(str(script_nonce), quote=True)}"' if script_nonce is not None else ""
        script = f"<script{nonce}>{LOADER_JS}</script>"
        # Keep WTForms' own safe-HTML type (Markup on WTForms 3, HTMLString on WTForms 2).
        return type(textarea)(str(textarea) + script)
