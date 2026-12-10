.PHONY: lint lint-strict install clean

FLAKE8_EXCLUDE = --extend-exclude=.venv,build,dist
MYPY_EXCLUDE = --exclude '^(\.venv|build|dist)/'

lint:
	flake8 . $(FLAKE8_EXCLUDE)
	mypy . $(MYPY_EXCLUDE) --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 . $(FLAKE8_EXCLUDE)
	mypy . $(MYPY_EXCLUDE) --strict

install:
	python3 -m pip install .

clean:
	rm -rf build dist mazegen.egg-info .mypy_cache .pytest_cache __pycache__
	find mazegen -type d -name __pycache__ -prune -exec rm -rf {} +
