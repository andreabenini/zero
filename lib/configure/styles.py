#
# Per panel stylesheets
#
import shutil
from .paths import DEFAULTS_DIR


# Marker for the generated section. Everything from here to the end of the
# stylesheet is rewritten on each run, anything above it belongs to the user
SPACER_MARKER = '/* Spacer widgets */'

# Spacer width when the widget doesn't set one
DEFAULT_SPACER_WIDTH = 100


