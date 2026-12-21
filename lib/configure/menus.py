#
# Menu sources: setup.xml (setup button) and power-menu.ini (power button)
#
import configparser
import xml.etree.ElementTree as ET

from .logger import log_error


# Maps ini appearance settings to fuzzel command line flags.
# section -> { ini key: fuzzel flag }. Quoted values are wrapped in single quotes
#
# apps-menu.ini and power-menu.ini are separate files parsed separately, a setting in one never reaches the other. Each menu keeps its own [position]
FUZZEL_FLAGS = {
    'colors': {
        'background':      ("--background",           True),
        'text':            ("--text-color",           True),
        'match':           ("--match-color",          True),
        'selection':       ("--selection-color",      True),
        'selection-text':  ("--selection-text-color", True),
        'selection-match': ("--selection-match-color", True),
        'border':          ("--border-color",         True),
    },
    'main': {
        'font':           ("--font",           True),
        'horizontal-pad': ("--horizontal-pad", False),
        'vertical-pad':   ("--vertical-pad",   False),
        'inner-pad':      ("--inner-pad",      False),
        'keyboard-focus': ("--keyboard-focus", False),
    },
    'border': {
        'width':  ("--border-width",  False),
        'radius': ("--border-radius", False),
    },
    'position': {
        'anchor':   ("--anchor",   False),
        'x-margin': ("--x-margin", False),
        'y-margin': ("--y-margin", False),
    },
}

# Close any fuzzel menu that is already open before opening a new one.
#
# Over a real window, focus-follows-mouse moves keyboard focus and fuzzel exits by itself.
# The panel is a layer-shell surface, it never takes keyboard focus, so an open menu survives hovering or clicking the
# panel and we end up with two menus stacked. Waybar has no hover event, click is the earliest we can act
DISMISS_OPEN_MENU = "pkill -x fuzzel"


# Make a menu button toggle instead of always opening.
#
# pkill exits 0 when it closed a menu, so `||` swallows that click and the menu stays closed.
# It exits 1 when nothing was open, and the menu opens. A `;` here would close and immediately
# reopen the menu on the same spot, which looks like the button did nothing.
#
# pkill can't tell which fuzzel menu is on screen, so a click on any menu button closes whichever
# one is open, and it takes a second click to open a different menu
def toggle_menu_command(command):
    return f"{DISMISS_OPEN_MENU} || {command}"


# Parse setup.xml and return list of (label, command) tuples
def parse_setup_menu(config_dir):
    setup_xml = config_dir / "setup.xml"
    if not setup_xml.exists():
        return []
    try:
        tree = ET.parse(setup_xml)
        root = tree.getroot()
        items = []
        # Find all item elements with label and Execute action
        for item in root.findall('.//item[@label]'):
            label = item.get('label')
            action = item.find('action[@name="Execute"]')
            if action is not None and action.get('command'):
                items.append((label, action.get('command')))
        return items
    except Exception as e:
        log_error(f"Failed to parse setup.xml: {e}")
        return []


# Parse apps-menu.ini and return the fuzzel arguments string.
# The Apps menu is fuzzel in launcher mode, it reads the installed .desktop
# files itself, so there is no item list here, only appearance and placement
def parse_apps_menu(config_dir):
    apps_menu_ini = config_dir / "apps-menu.ini"
    if not apps_menu_ini.exists():
        return ""
    try:
        config = configparser.ConfigParser()
        config.read(apps_menu_ini)
        return " ".join(_build_fuzzel_args(config))
    except Exception as e:
        log_error(f"Failed to parse apps-menu.ini: {e}")
        return ""


# Parse power-menu.ini and return (items, fuzzel_args)
#
# @return tuple: (items_list, fuzzel_args_string)
#                   items_list:          list of (label, command) tuples
#                   fuzzel_args_string:  string of fuzzel command-line arguments
def parse_power_menu(config_dir, mode):
    power_menu_ini = config_dir / "power-menu.ini"
    if not power_menu_ini.exists():
        return ([], "")
    try:
        config = configparser.ConfigParser()
        config.optionxform = str            # Keep labels verbatim, don't lowercase them
        config.read(power_menu_ini)
        items       = _parse_menu_items(config, mode)
        fuzzel_args = _build_fuzzel_args(config)
        return (items, " ".join(fuzzel_args))
    except Exception as e:
        log_error(f"Failed to parse power-menu.ini: {e}")
        return ([], "")


# Read menu items. A mode specific section replaces [items] entirely when present
def _parse_menu_items(config, mode):
    mode_section = f"items.{mode}"
    section = mode_section if mode_section in config else 'items'
    if section not in config:
        return []
    return [(label, command) for label, command in config[section].items()]


# Translate appearance sections into fuzzel command line flags
def _build_fuzzel_args(config):
    args = []
    for section, mapping in FUZZEL_FLAGS.items():
        if section not in config:
            continue
        values = config[section]
        for key, (flag, quoted) in mapping.items():
            if key in values:
                args.append(f"{flag}='{values[key]}'" if quoted else f"{flag}={values[key]}")
    # Dmenu section is a boolean switch rather than a value
    if 'dmenu' in config:
        dmenu = config['dmenu']
        if dmenu.get('exit-immediately-if-empty', '').lower() in ['yes', 'true', '1']:
            args.append("--exit-immediately-if-empty")
    return args


# Build a fuzzel dmenu shell command that runs the chosen item's command
def build_menu_command(items, fuzzel_args=""):
    labels = [label for label, _ in items]
    menu_string = "\\n".join(labels)
    fuzzel_cmd = f"echo -e '{menu_string}' | fuzzel --dmenu --lines={len(labels)}"
    if fuzzel_args:
        fuzzel_cmd = f"{fuzzel_cmd} {fuzzel_args}"
    on_click = f"{fuzzel_cmd} | {{ read choice; case \"$choice\" in "
    for label, command in items:
        on_click += f'"{label}") {command};;' if command else f'"{label}") ;;'
    on_click += " esac; }"
    # A pipeline binds tighter than `||`, so the whole menu pipeline is what gets skipped
    return toggle_menu_command(on_click)
