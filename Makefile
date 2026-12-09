.PHONY: lint lint-strict install clean

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

install:
	python3 -m pip install .

clean:
	rm -rf build dist mazegen.egg-info .mypy_cache .pytest_cache __pycache__
	find mazegen -type d -name __pycache__ -prune -exec rm -rf {} +
