"""Enable `python3 -m cohort_cliff` CLI execution."""

import sys

from cohort_cliff.cli import main

if __name__ == "__main__":
    sys.exit(main())
