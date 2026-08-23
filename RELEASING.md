# Releasing

This project uses standard PEP 517 builds and derives package versions from git
tags with `setuptools-scm`.

## One-time setup

Create a PyPI Trusted Publisher for this repository:

- PyPI project: `pykmtronic`
- GitHub owner: `dgomes`
- GitHub repository name: `pykmtronic`
- GitHub workflow filename: `python-publish.yml`
- GitHub environment name: `pypi`

The environment name is optional in PyPI, but this workflow uses the `pypi`
environment, so the PyPI publisher must include the same environment name.

## Local checks

Use the project virtualenv for release tooling:

```console
python3 -m venv .venv
.venv/bin/pip install -e ".[release,test]"
.venv/bin/python -m pytest
.venv/bin/python -m build
.venv/bin/python -m twine check dist/*
```

The same checks are available through `make release-check`.

## Publish

1. Update `CHANGES.md`.
2. Commit the release changes.
3. Create and push a version tag:

```console
git tag 0.4.0
git push origin 0.4.0
```

GitHub Actions will build the source distribution and wheel, then publish them
to PyPI through Trusted Publishing.

## Troubleshooting

If PyPI reports `invalid-publisher`, the workflow ran successfully enough to
request an OIDC token, but PyPI could not find a Trusted Publisher matching the
token claims. Check the PyPI publisher configuration against the failed action
log. For this workflow the expected claims are:

- `repository`: `dgomes/pykmtronic`
- `repository_owner`: `dgomes`
- `workflow_ref`: `dgomes/pykmtronic/.github/workflows/python-publish.yml@refs/tags/<version>`
- `environment`: `pypi`

Common fixes:

- Add the Trusted Publisher on the existing `pykmtronic` project under PyPI's
  project publishing settings.
- Use `python-publish.yml` as the workflow filename, not the full
  `.github/workflows/python-publish.yml` path.
- Set the PyPI publisher environment to `pypi`, or remove the GitHub
  environment from the workflow and publisher if you decide not to use one.
- Re-run the failed GitHub Actions job after fixing PyPI; the tag does not need
  to be recreated if no package was uploaded.
