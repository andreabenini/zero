#
# Waybar panel generation
#
import json
from .logger  import log_error
from .styles  import ensure_panel_style, generate_spacer_css
from .widgets import parse_widgets, place_widgets

