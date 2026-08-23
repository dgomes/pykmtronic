.PHONY: build check-dist clean release-check test

PYTHON ?= .venv/bin/python

test:
	$(PYTHON) -m pytest

build:
	$(PYTHON) -m build

check-dist:
	$(PYTHON) -m twine check dist/*

clean:
	rm -rf build dist *.egg-info

release-check: clean test build check-dist
