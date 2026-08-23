# Releasing

This project uses standard PEP 517 builds and derives package versions from git
tags with `setuptools-scm`.

## One-time setup

Create a PyPI Trusted Publisher for this repository:

- Project: `pykmtronic`
- Owner/repository: `dgomes/pykmtronic`
- Workflow: `python-publish.yml`
- Environment: `pypi`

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
