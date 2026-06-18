.PHONY: install dev test data pilot dashboard demo clean all

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest -q

data:
	python datasets/build_seed.py

pilot: data
	aup run --config configs/pilot.yaml

dashboard:
	python dashboards/build_dashboard.py results/pilot_mock

demo:
	aup demo

all: dev data pilot dashboard test

clean:
	rm -rf results/ .aup_cache/ **/.cache/ dashboards/dashboard.html
	find . -type d -name __pycache__ -exec rm -rf {} +
