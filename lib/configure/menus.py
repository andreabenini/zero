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
