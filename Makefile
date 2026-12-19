PYTHON ?= python3

.PHONY: help check-python doctor demo bundle test portfolio verify quality visuals

help:
	@echo "High-Stakes Analytics & Decision Lab"
	@echo "  make doctor     Audit the local runtime and compact Skill package"
	@echo "  make demo       Build a safe synthetic readiness walkthrough"
	@echo "  make bundle     Rebuild the compact installable Skill package"
	@echo "  make test       Run the standalone regression suite"
	@echo "  make portfolio  Rebuild and compare all thirty projects"
	@echo "  make verify     Run tests and the complete portfolio rebuild"
	@echo "  make quality    Run tracked-secret, Ruff, mypy, and prose checks"
	@echo "  make visuals    Regenerate canonical README, report, and case visuals"

check-python:
	@$(PYTHON) -c 'import sys; sys.exit("Python 3.11 or newer is required") if sys.version_info < (3, 11) else None'

doctor: check-python
	$(PYTHON) scripts/doctor.py

demo: check-python
	$(PYTHON) scripts/quickstart_demo.py --output-dir build/demo

bundle: check-python
	$(PYTHON) scripts/build_skill_bundle.py

test: check-python
	$(PYTHON) -m unittest discover -s tests -v

portfolio: check-python
	$(PYTHON) scripts/verify_portfolio_reproducibility.py

verify: test portfolio
	$(PYTHON) -m transfer.shared --check
	$(PYTHON) -m unittest transfer.test_shared

quality:
	$(PYTHON) scripts/check_tracked_secrets.py
	ruff check scripts tests transfer/shared.py transfer/test_shared.py examples/real-data-cases/projects/_shared/safe_external_io.py examples/real-data-cases/projects/_shared/applied_*.py examples/real-data-cases/projects/*/study.py examples/real-data-cases/projects/*/extract.py examples/real-data-cases/projects/*/benchmark_solver.py examples/real-data-cases/source_tools/*.py
	mypy
	codespell --config .codespellrc README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md VERSIONING.md demo docs references scripts skills tests

visuals: check-python
	$(PYTHON) scripts/build_readme_visuals.py
	$(PYTHON) scripts/build_terminal_decision_reports.py
	$(PYTHON) scripts/build_case_examples.py
	$(PYTHON) scripts/build_portfolio_demo.py
	$(PYTHON) scripts/build_skill_bundle.py
