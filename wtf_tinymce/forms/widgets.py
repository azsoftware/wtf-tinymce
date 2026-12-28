import json

from wtforms.widgets import TextArea

DEFAULT_SCRIPT_URL = "https://cdn.jsdelivr.net/npm/tinymce@8/tinymce.min.js"

# Identical for every field, so a strict Content-Security-Policy can allow it by hash.
# It reads its settings from the textarea rendered just before it, loads the Script URL
# once per page (or reuses an already loaded TinyMCE), then initializes the editor.
LOADER_SCRIPT = """<script>
(function (textarea) {
  var url = textarea.getAttribute("data-tinymce-script-url");
  var options = JSON.parse(textarea.getAttribute("data-tinymce-options"));
  var loader = window.__wtfTinyMce || (window.__wtfTinyMce = {});
  if (!loader.ready) {
    loader.ready = window.tinymce ? Promise.resolve() : new Promise(function (resolve, reject) {
      var script = document.createElement("script");
      script.src = url;
      // Tiny Cloud checks API keys against the referrer origin.
      script.referrerPolicy = "origin";
      script.onload = resolve;
      script.onerror = function () { reject(new Error("wtf-tinymce: failed to load " + url)); };
      document.head.appendChild(script);
    });
  }
  loader.ready.then(function () {
    options.target = textarea;
    window.tinymce.init(options);
  }, function (error) {
    console.error(error);
  });
})(document.currentScript.previousElementSibling);
</script>"""


class TinyMce(TextArea):
    """
    Rich text widget with Tiny MCE.
    """

    def __call__(self, field, **kwargs):
        c = kwargs.pop("class", "") or kwargs.pop("class_", "")
        if c:
            kwargs["class"] = f"richtext {c}"
        else:
            kwargs["class"] = "richtext"
        kwargs["data-tinymce-script-url"] = DEFAULT_SCRIPT_URL
        kwargs["data-tinymce-options"] = json.dumps(getattr(field, "tinymce_options", {}))

        textarea = super().__call__(field, **kwargs)
        # Keep WTForms' own safe-HTML type (Markup on WTForms 3, HTMLString on WTForms 2).
        return type(textarea)(str(textarea) + LOADER_SCRIPT)
