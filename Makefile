PYTHON ?= python3
PYTEST = $(PYTHON) -m pytest

.DEFAULT_GOAL := help

.PHONY: help test run check install clean

help:
	@echo "epoch"
	@echo "  make test     run the test suite"
	@echo "  make run      show a few conversions"
	@echo "  make check    byte-compile epoch.py"
	@echo "  make install  install with pipx"
	@echo "  make clean    remove caches and build artifacts"

test:
	$(PYTEST) -q

run:
	@$(PYTHON) epoch.py 0 --utc
	@$(PYTHON) epoch.py 1700000000123 --utc --iso
	@$(PYTHON) epoch.py "2026-11-30" --utc

check:
	$(PYTHON) -m py_compile epoch.py

install:
	pipx install .

clean:
	rm -rf __pycache__ tests/__pycache__ .pytest_cache build dist *.egg-info
