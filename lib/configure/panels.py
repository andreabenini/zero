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


# Write one waybar config and stylesheet per panel
def _generate_panels(config, config_dir, mode):
    panels_config = config.get('panels', [])
    if not isinstance(panels_config, list):
        log_error("panels must be a list")
        print("Error: panels must be a list")
        return
    if not panels_config:
        print("Warning: panels is empty, no waybar configs generated")
        return
    for panel in panels_config:
        if not isinstance(panel, dict):
            log_error(f"Skipping invalid panel entry: {panel}")
            continue
        # Require name field, it decides the generated file names
        panel_name = panel.get('name')
        if not panel_name:
            log_error("Panel missing 'name' field, skipping")
            print("Warning: Panel missing 'name' field, skipping")
            continue
        ensure_panel_style(config_dir, panel_name)
        align  = validate_alignment(panel.get('align', 'top'))
        parsed = parse_widgets(panel)
        waybar_config = build_panel_config(parsed, align, config_dir, mode)
        waybar_dir = config_dir / "waybar"
        waybar_dir.mkdir(exist_ok=True)
        with open(waybar_dir / f"config-{panel_name}", 'w') as f:
            json.dump(waybar_config, f, indent=2)
        print(f"- Generated waybar config: config-{panel_name}")
        generate_spacer_css(config_dir, panel_name, parsed)


# Validate panel alignment, return valid value or default to top
def validate_alignment(align):
    if align not in VALID_ALIGNMENTS:
        log_error(f"Invalid panel alignment: {align}, using default 'top'")
        print(f"Warning: Invalid panel alignment '{align}', using 'top'")
        return 'top'
    return align


# Build the waybar JSON for a single panel from its parsed widget list
def build_panel_config(parsed, align, config_dir, mode):
    modules_left, modules_right, resolved = place_widgets(parsed)
    waybar_config = {
        "layer": "top",
        "position": align,
        "height": PANEL_HEIGHT,
        "modules-left": modules_left,
        "modules-center": [],
        "modules-right": modules_right,
    }
    # Ask each widget for its module definition. A builder returning None means
    # the widget can't work, so its module id is dropped from the panel as well
    ctx = {'config_dir': config_dir, 'mode': mode}
    for name, options, module_id, builder in resolved:
        definition = builder(options, ctx)
        if definition is None:
            waybar_config["modules-left"]  = [m for m in waybar_config["modules-left"]  if m != module_id]
            waybar_config["modules-right"] = [m for m in waybar_config["modules-right"] if m != module_id]
            continue
        waybar_config[module_id] = definition
    return waybar_config