.PHONY: build check-dist clean release-check

PYTHON ?= .venv/bin/python

build:
	$(PYTHON) -m build

check-dist:
	$(PYTHON) -m twine check dist/*

clean:
	rm -rf build dist *.egg-info

release-check: clean build check-dist
