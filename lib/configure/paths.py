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

# Defaults applied at runtime when config.yaml omits a field
# These are never written back to the user's config.yaml
#
# Last resort for background and screen rather than the source of them: those
# two are read from defaults/config.yaml, so that the file a new profile is
# built from and the values an existing profile falls back on are one thing
# instead of two. See config._shipped_defaults(), which is also where the
# reasoning is. What is left here for them is the answer to "the shipped file is
# missing or unreadable", and the numbers are chosen to be safe rather than
# good: 1024x768 is a size every screen can show, not a size anyone wants.
#
# startup is different and stays here on purpose. defaults/config.yaml lists
# foot twice, as an illustration of how the section is written, and an
# illustration is not a fallback - a profile that omits startup should get one
# terminal, not two. Sections not named here have no default at all, which is
# load-bearing for panels: the shipped file documents itself as removable to
# turn panels off, and that only works because nothing puts them back
BUILTIN_DEFAULTS = {
    'background': {
        'type': 'color',
        'value': '#1a1a1a'
    },
    'screen': {
        'resolution': '1024x768'
    },
    'startup': ['foot']
}
