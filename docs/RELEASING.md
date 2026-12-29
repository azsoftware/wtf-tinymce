# Releasing

Releases are published by [`.github/workflows/release.yml`](../.github/workflows/release.yml) when a `v*` tag is pushed. The workflow:

1. checks that the tag is on `master` and matches the package version;
2. builds the package, runs `twine check`, and smoke-tests the wheel;
3. waits for approval in the `pypi` environment;
4. publishes to PyPI with trusted publishing (no API tokens);
5. creates the GitHub Release with the wheel and sdist attached. Versions like `1.0.0rc1` are marked as pre-releases.

## One-time setup

1. **PyPI trusted publisher.** On pypi.org, open *Your projects* → `wtf-tinymce` → *Manage* → *Publishing*, and add a GitHub publisher:
   - Owner: `azsoftware`
   - Repository: `wtf-tinymce`
   - Workflow name: `release.yml`
   - Environment name: `pypi`
2. **GitHub environment.** In the repository: *Settings* → *Environments* → *New environment* named `pypi`.
   - Under *Deployment protection rules*, enable *Required reviewers* and add yourself.
   - Leave *Prevent self-review* off. You push the tag and approve the run yourself, so turning it on would block every release.
   - Optionally, restrict *Deployment branches and tags* to tags matching `v*`.
3. **Optional: tag ruleset.** Anyone with write access can push a `v*` tag. The approval step stops it from being published, but a tag ruleset (*Settings* → *Rules* → *Rulesets*) can limit who may create `v*` tags in the first place.

## Making a release

1. On `develop`, set the version, commit and push:
   ```sh
   uv version 1.0.0rc1   # or 1.0.0, 1.1.0, ...
   uv lock && (cd examples/flask && uv lock)   # older uv doesn't relock in `uv version`
   git commit -am "Release 1.0.0rc1"
   git push origin develop
   ```
2. Merge `develop` into `master` and push it, either through a pull request on GitHub or locally:
   ```sh
   git checkout master && git pull
   git merge develop
   git push origin master
   ```
3. Tag the commit on `master` and push the tag:
   ```sh
   git tag v1.0.0rc1
   git push origin v1.0.0rc1
   ```
4. In GitHub *Actions* → *Release*, review the run and approve the `pypi` deployment.
5. Check the result:
   - PyPI: https://pypi.org/project/wtf-tinymce/
   - The GitHub Release for the tag. Its notes start with an install line and a link to the upgrade guide, followed by notes GitHub generates from merged pull requests. Edit them if needed.

To rehearse, use a pre-release version (`1.0.0rc1`). pip installs it only when asked (`pip install --pre wtf-tinymce` or `wtf-tinymce==1.0.0rc1`).

## When something fails

- **A check fails** (tag not on `master`, or the tag doesn't match the version): nothing was published. Delete the tag (`git push --delete origin v1.0.0rc1 && git tag -d v1.0.0rc1`), fix the problem, and tag again.
- **The PyPI publish fails:** fix the cause (usually the trusted publisher settings) and use *Re-run failed jobs*.
- **The GitHub Release job fails after PyPI succeeded:** use *Re-run failed jobs*. It finishes the release, including one that was created but has missing files. Don't re-run the PyPI job: that version is already on PyPI.
- **A broken version was published:** PyPI never accepts the same version twice. Release a new version number (and optionally *yank* the broken one on PyPI).
