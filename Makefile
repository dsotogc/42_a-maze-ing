.PHONY: lint lint-strict install run debug clean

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

run:
	python3 a_maze_ing.py config.txt

debug:
	python3 -m pdb a_maze_ing.py config.txt

clean:
	rm -rf build dist mazegen.egg-info .mypy_cache .pytest_cache __pycache__
	find application mazegen -type d -name __pycache__ -prune -exec rm -rf {} +
