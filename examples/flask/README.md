# wtf-tinymce Flask example

Two forms with three TinyMCE fields between them. TinyMCE loads once, and each field has its own options. A shared subclass sets `license_key: "gpl"`, and every field sanitizes submitted HTML with nh3. After submitting, the page shows the sanitized HTML you would store.

The example uses the library from this checkout (editable), so local changes show up immediately.

## Run

```sh
cd examples/flask
uv run flask --app app run --debug
```

Open http://127.0.0.1:5000/.

## Browser test

```sh
uv run --group e2e pytest --e2e
```

Plain `pytest` skips it, because it needs a browser and network access.

The test starts the app, opens it in your installed Google Chrome through Playwright, and checks that:
- TinyMCE is requested once;
- all three editors start and are editable;
- submitted HTML comes back sanitized.

It needs network access to jsDelivr. To use Playwright's own Chromium instead of Chrome, run `uv run --group e2e playwright install chromium` and set `PLAYWRIGHT_CHANNEL=""`.
