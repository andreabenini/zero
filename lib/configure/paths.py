#
# Project paths and configuration defaults
#
from pathlib import Path


# Project paths. This module lives in <project>/lib/configure/, so the root is
# three levels up. LIB_DIR holds the scripts that are never run from the project
# itself, the clipboard pair among them.
# error.log is deliberately absent: it lives in the profile directory, which is a
# runtime value rather than a project path, so logger.py owns it
LIB_DIR         = Path(__file__).parent.parent
PROJECT_ROOT    = LIB_DIR.parent
DEFAULTS_DIR    = PROJECT_ROOT / "defaults"

