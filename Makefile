.PHONY: verify test lint hygiene numbers clean

verify: hygiene lint test numbers

hygiene:
	python3 tools/check_repo_hygiene.py

lint:
	python3 tools/check_lint.py

test:
	PYTHONPATH=src python3 tools/run_tests.py

numbers:
	python3 tools/check_numbers.py

clean:
	rm -f junit.xml coverage.json
