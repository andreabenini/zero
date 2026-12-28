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


# Generate waybar configuration files for every panel in config.yaml
def generate_waybar(config, config_dir, mode):
    # Clean up old generated config files, stale panels must not survive a rename
    waybar_dir = config_dir / "waybar"
    if waybar_dir.exists():
        for file in waybar_dir.glob("config*"):
            if file.is_file():
                file.unlink()
                print(f"  Cleaned up: {file.name}")
    _generate_panels(config, config_dir, mode)


