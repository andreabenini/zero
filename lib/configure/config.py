#
# Config directory provisioning, validation and config.yaml loading
#
import sys
import yaml
import shutil
import re
import xml.etree.ElementTree as ET

from .paths  import DEFAULTS_DIR, BUILTIN_DEFAULTS
from .logger import log_error


# Files copied from defaults/ when missing from the user's config directory.
# Note: waybar style files are copied on-demand per panel, see styles.ensure_panel_style()
REQUIRED_FILES = [
    "config.yaml",
    "rc.xml",
    "menu.xml",
    "setup.xml",
    "power-menu.ini",
    "apps-menu.ini",
    "themerc-override"
]

# XML files validated before labwc is allowed to start
VALIDATED_XML = ["rc.xml", "menu.xml", "setup.xml"]


# Ensure config directory exists and has all required files
def ensure_files(config_dir):
    # Create directory if it doesn't exist
    if not config_dir.exists():
        print(f"Creating config directory: {config_dir}")
        config_dir.mkdir(parents=True, exist_ok=True)
    # Copy all missing files from defaults, never overwrite what the user already has
    for file_rel in REQUIRED_FILES:
        src = DEFAULTS_DIR / file_rel
        dst = config_dir / file_rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"    Copied from defaults: {file_rel}")
    # Verify config.yaml exists
    if not (config_dir / "config.yaml").exists():
        print(f"Error: Failed to create config.yaml in {config_dir}")
        sys.exit(1)


# Record the mode the profile was last configured with
def write_mode(config_dir, mode):
    mode_file = config_dir / "mode"
    with open(mode_file, 'w') as f:
        f.write(mode + '\n')
    print(f"- Generated {mode_file}")


# Record the profile's own absolute path, so anything running inside the session
# can find the directory it was launched from.
#
# labwc reads this file from the directory given to -C and applies each line with
# setenv() before running autostart, so the variable lands in labwc's own
# environment and every child inherits it - not just what autostart launches, but
# clients spawned from keybinds and menus too.
#
# The value is written bare. labwc parses the file itself rather than sourcing it
# as a shell script, so quotes would end up inside the value
def write_environment(config_dir):
    env_file = config_dir / "environment"
    with open(env_file, 'w') as f:
        f.write("# Auto-generated - DO NOT EDIT MANUALLY\n")
        f.write(f"ZERO_PROFILE={config_dir}\n")
    print(f"- Generated {env_file}")


# Validate static XML configuration files, exits on syntax errors
def validate_xml(config_dir):
    all_valid = True
    for file_name in VALIDATED_XML:
        file_path = config_dir / file_name
        if not file_path.exists():
            log_error(f"Warning: Configuration file not found: {file_path.name}")
            print(f"Warning: Configuration file not found: {file_path.name}")
            continue
        try:
            ET.parse(file_path)
        except ET.ParseError as e:
            error_msg = f"XML Syntax Error in {file_path.name}: {e}"
            log_error(error_msg)
            print(f"Error: {error_msg}")
            all_valid = False
    if not all_valid:
        print("Configuration failed due to XML syntax errors. See error.log for details.")
        sys.exit(1)


# Validate resolution format (WIDTHxHEIGHT)
def validate_resolution(resolution):
    if not isinstance(resolution, str):
        return False
    return re.match(r'^\d+x\d+$', resolution) is not None


# Load config.yaml and fill in missing defaults in memory.
# The user's config.yaml is never modified
def load_config(config_dir):
    config_yaml = config_dir / "config.yaml"
    try:
        with open(config_yaml, 'r') as f:
            config = yaml.safe_load(f) or {}
    except Exception as e:
        log_error(f"Failed to parse {config_yaml}: {e}")
        print(f"Error parsing {config_yaml}, check error.log")
        sys.exit(1)

    modified = _apply_defaults(config)
    if modified:
        print("    Note: Some optional config fields are missing, using defaults")
    return config


# Read once per run and kept: _apply_defaults asks for it several times and the
# file cannot change underneath a run
_shipped = None


# The background and screen defaults, taken from defaults/config.yaml.
#
# The same file a new profile is copied from, read a second time for the fields
# an existing profile leaves out. There used to be two sets of numbers and they
# disagreed - a dict in paths.py said 1024x768 while the shipped file said
# 1920x1080 - and the disagreement survived because the two are reached by
# different routes. ensure_files() copies the file when a profile has no
# config.yaml at all; this runs when a profile has one with a section missing.
# Only the second route ever looked at the dict, so nothing put the two values
# side by side until somebody emptied a section and noticed the resolution
# change.
#
# Restricted to background and screen, and the restriction is the point rather
# than an unfinished job. The rest of that file is an illustration of what can
# be written, not a statement of what should happen when nothing is: startup
# lists foot twice, and panels is documented as removable. Their defaults stay
# in BUILTIN_DEFAULTS, or stay absent. See the comment there.
#
# BUILTIN_DEFAULTS goes underneath rather than being replaced. The file supplies
# what it has and the built-in values cover the rest, so every key the callers
# index by name is there whatever state defaults/config.yaml is in - missing,
# unparseable, or simply written without a value, which yaml hands back as None
# and which is skipped here for the same reason _apply_defaults skips it below
def _shipped_defaults():
    global _shipped
    if _shipped is not None:
        return _shipped
    shipped_yaml = DEFAULTS_DIR / "config.yaml"
    try:
        with open(shipped_yaml, 'r') as f:
            shipped = yaml.safe_load(f) or {}
    except Exception as e:
        log_error(f"Failed to read defaults from {shipped_yaml}: {e}, using built-in values")
        shipped = {}
    _shipped = {}
    for key in ('background', 'screen'):
        values  = dict(BUILTIN_DEFAULTS[key])
        section = shipped.get(key)
        if isinstance(section, dict):
            values.update({k: v for k, v in section.items() if v is not None})
        _shipped[key] = values
    # The shipped resolution is checked here because nothing else checks it:
    # validate_resolution() below only ever sees what the user wrote, so a typo
    # in defaults/config.yaml would be handed to wlr-randr unexamined
    if not validate_resolution(_shipped['screen']['resolution']):
        log_error(f"Invalid resolution in {shipped_yaml}: {_shipped['screen']['resolution']}, using built-in default")
        _shipped['screen']['resolution'] = BUILTIN_DEFAULTS['screen']['resolution']
    return _shipped


# Fill missing fields from the defaults, returns True if anything was defaulted
def _apply_defaults(config):
    modified  = False
    defaults  = _shipped_defaults()

    # A section written with nothing under it - `startup:` and then the end of
    # the file - is not an empty list to yaml, it is None. Every check below
    # asks whether a key is present, and a key like that is present, so without
    # this loop each one reads None as if the user had configured something.
    #
    # The two halves mean different things on purpose. background and screen
    # have to end up with values, so writing the heading and nothing else is
    # taken as not having written it: the key is dropped here and the defaults
    # below fill it in, where before `'type' not in None` raised TypeError and
    # took the whole run down. startup and panels are lists of things to do, so
    # an empty heading is read as none of them - which is what it looks like it
    # means. That last one is the bug this was found through: `startup:` on its
    # own logged "startup must be a list" and launched foot, so a profile that
    # asked for no startup programs opened a terminal every time.
    for key in ('background', 'screen'):
        if key in config and config[key] is None:
            del config[key]
    for key in ('startup', 'panels'):
        if key in config and config[key] is None:
            config[key] = []

    # Copied on the way out, every time. What _shipped_defaults() hands back is
    # one dict held for the whole run, and this is the only place it is written
    # into a config that other modules go on to edit
    if 'background' not in config:
        config['background'] = dict(defaults['background'])
        modified = True
    else:
        for key in ('type', 'value'):
            if key not in config['background']:
                config['background'][key] = defaults['background'][key]
                modified = True

    # A screen section that exists gets its resolution checked and nothing else.
    # focus is left to rcxml.py, which has its own default for it - so the
    # shipped focus arrives only with a whole missing section, above, and not
    # key by key. Deliberate: filling it in here would quietly change the
    # behaviour of every profile that spells out a resolution and stops there
    if 'screen' not in config:
        config['screen'] = dict(defaults['screen'])
        modified = True
    elif 'resolution' not in config['screen']:
        config['screen']['resolution'] = defaults['screen']['resolution']
        modified = True
    elif not validate_resolution(config['screen']['resolution']):
        log_error(f"Invalid resolution format: {config['screen']['resolution']}, using default")
        config['screen']['resolution'] = defaults['screen']['resolution']
        modified = True

    if 'startup' not in config:
        config['startup'] = list(BUILTIN_DEFAULTS['startup'])
        modified = True

    return modified
