.PHONY: test lint schema check

test:  ## fast unit tests
	python -m pytest

lint:
	ruff check .
	ruff format --check .

schema:  ## regenerate schema/order.schema.json from the models
	python scripts/gen_schema.py

check: lint  ## everything CI runs
	python -m pytest -m "integration or not integration"
	python scripts/gen_schema.py --check
