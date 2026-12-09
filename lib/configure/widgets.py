#
# Panel widgets
#
# Every widget is one builder function plus one WIDGETS entry at the bottom of
# this file. To add a widget: write its builder, add its line to WIDGETS, done
#
from .logger import log_error
from .menus  import parse_setup_menu, parse_power_menu, parse_apps_menu, build_menu_command, toggle_menu_command


# ========== Widget builders ==========
#
# Each builder takes the widget's options from config.yaml plus a ctx dict
# holding 'config_dir' and 'mode', and returns the waybar module definition.
# Returning None omits the widget completely, module id included

def build_menu(options, ctx):
    icon = options.get('icon', '')
    text = options.get('text', '')
    # Default to "Apps" if both are empty
    if not icon and not text:
        text = "Apps"
    button_format = " ".join(part for part in (icon, text) if part)
    # Launcher mode, fuzzel lists the installed .desktop files itself
    fuzzel_args = parse_apps_menu(ctx['config_dir'])
    fuzzel_cmd  = f"fuzzel {fuzzel_args}" if fuzzel_args else "fuzzel"
    return {
        "format": button_format,
        "on-click": toggle_menu_command(fuzzel_cmd),
        "tooltip": False
    }

def build_spacer(options, ctx):
    return { "format": " ", "tooltip": False }

def build_windowlist(options, ctx):
    taskbar = {
        "format":    options.get('format', '{icon} {name}'),
        "icon-size": options.get('icon-size', 16),
        "on-click":  options.get('on-click', 'activate')
    }
    # Optional settings, only emitted when the user set them
    for key in ('tooltip', 'all-outputs', 'on-click-right'):
        if key in options:
            taskbar[key] = options[key]
    return taskbar

def build_tray(options, ctx):
    return { "spacing": 10 }

def build_setup(options, ctx):
    icon = options.get('icon', '')
    text = options.get('text', '')
    # Default to "Setup" if both are empty
    if not icon and not text:
        text = "Setup"
    button_format = " ".join(part for part in (icon, text) if part)
    menu_items = parse_setup_menu(ctx['config_dir'])
    if not menu_items:
        return None
    return {
        "format": button_format,
        "on-click": build_menu_command(menu_items),
        "tooltip": False
    }

def build_clock(options, ctx):
    return {
        "format": "{:%H:%M}",
        "format-alt": "{:%Y-%m-%d %H:%M}",
        "tooltip-format": "<tt><small>{calendar}</small></tt>",
        "calendar": {
            "mode": "year",
            "mode-mon-col": 3,
            "format": {
                "months":   "<span color='#ffead3'><b>{}</b></span>",
                "days":     "<span color='#ecc6d9'><b>{}</b></span>",
                "weekdays": "<span color='#ffcc66'><b>{}</b></span>",
                "today":    "<span color='#ff6699'><b><u>{}</u></b></span>"
            }
        }
    }

def build_power(options, ctx):
    menu_items, fuzzel_args = parse_power_menu(ctx['config_dir'], ctx['mode'])
    if not menu_items:
        # Nothing to show: drop the button entirely rather than render a dead one
        log_error(f"No power menu items for mode '{ctx['mode']}' in power-menu.ini, power button removed")
        print(f"Warning: No power menu items defined for mode '{ctx['mode']}', power button removed")
        return None
    return {
        "format": "⏻",
        "on-click": build_menu_command(menu_items, fuzzel_args),
        "tooltip": False
    }


# ========== Widget registry ==========
#
# name -> (side, module id, builder)
#   side:      'left' or 'right', which end of the panel the widget sits in
#   module id: waybar module name, '{n}' is replaced by the spacer number
WIDGETS = {
    'menu':       ('left',  "custom/menu",       build_menu),
    'spacer':     ('left',  "custom/spacer-{n}", build_spacer),
    'windowlist': ('left',  "wlr/taskbar",       build_windowlist),
    'tray':       ('right', "tray",              build_tray),
    'setup':      ('right', "custom/setup",      build_setup),
    'clock':      ('right', "clock",             build_clock),
    'power':      ('right', "custom/power",      build_power),
}


# Read the widget list from a panel, returns list of (name, options) tuples.
# Invalid or empty entries are skipped
def parse_widgets(panel):
    widgets = panel.get('widgets', [])
    if not isinstance(widgets, list):
        log_error(f"Panel '{panel.get('name', '?')}' missing or invalid 'widgets' section")
        return []
    parsed = []
    for widget_item in widgets:
        if not isinstance(widget_item, dict):
            log_error(f"Invalid widget item: {widget_item}")
            continue
        if not widget_item:
            continue
        name = list(widget_item.keys())[0]
        options = widget_item.get(name, {})
        if not isinstance(options, dict):
            options = {}
        parsed.append((name, options))
    return parsed

# Resolve widgets to module ids and sides, skipping unknown names.
# Returns (modules_left, modules_right, resolved), resolved being a list of
# (name, options, module_id, builder) in declaration order
def place_widgets(parsed):
    modules_left  = []
    modules_right = []
    resolved      = []
    spacer_count  = 0
    for name, options in parsed:
        if name not in WIDGETS:
            log_error(f"Unknown widget: {name}")
            print(f"Warning: Unknown widget '{name}', skipping")
            continue
        side, module_id, builder = WIDGETS[name]
        if name == 'spacer':
            spacer_count += 1
            module_id = module_id.format(n=spacer_count)
        (modules_left if side == 'left' else modules_right).append(module_id)
        resolved.append((name, options, module_id, builder))
    return modules_left, modules_right, resolved