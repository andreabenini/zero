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


# Ensure panel has a style file, copy from defaults if missing
def ensure_panel_style(config_dir, panel_name):
    waybar_dir = config_dir / "waybar"
    waybar_dir.mkdir(exist_ok=True)
    style_file = waybar_dir / f"style-{panel_name}.css"
    if not style_file.exists():
        shutil.copy2(DEFAULTS_DIR / "waybar" / "style.css", style_file)
        print(f"  Copied style from defaults: style-{panel_name}.css")
