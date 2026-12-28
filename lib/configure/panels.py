#
# Waybar panel generation
#
import json
from .logger  import log_error
from .styles  import ensure_panel_style, generate_spacer_css
from .widgets import parse_widgets, place_widgets


# Panel positions accepted by waybar
VALID_ALIGNMENTS = ['top', 'bottom', 'left', 'right']

# Panel height in pixels
PANEL_HEIGHT = 30


