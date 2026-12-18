"""Allow running via `python -m knitting_pattern_adapter`."""

import sys
from .cli import main

sys.exit(main() or 0)
