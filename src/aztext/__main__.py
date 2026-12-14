"""Allow ``python -m aztext``."""

import sys

from aztext.cli import main

if __name__ == "__main__":
    sys.exit(main())
