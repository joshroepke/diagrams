.PHONY: install render clean

install:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

render:
	.venv/bin/python src/aws_platform.py

clean:
	rm -rf src/__pycache__ src/*.gv
