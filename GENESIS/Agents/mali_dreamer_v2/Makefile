PYTHON ?= python

.PHONY: install-dev
install-dev:
	$(PYTHON) -m pip install -e .[dev]

.PHONY: install
install:
	$(PYTHON) -m pip install -e .

.PHONY: run-gui
run-gui:
	$(PYTHON) -m mali_dreamer.interface.mali_gui
