#
# Clipboard sharing between a nested session and the desktop it runs inside
#
# Nested mode gets this automatically, there is nothing to configure. Standalone
# has no outer session to talk to, so nothing is installed and any copy left by
# a previous nested run is removed.
#
# Nothing here asks which desktop or which distribution is in use. The outer
# session is probed for what it can do and the answer picks a route, so a
# compositor nobody has heard of resolves itself the same way GNOME does
#
import os
import sys
import shlex
import shutil
import subprocess

from .paths  import LIB_DIR
from .logger import log_error


# Copied into the profile directory in nested mode, removed in standalone
BRIDGE   = "clipboard-bridge.sh"
DOORBELL = "clipboard-doorbell.py"

# Binaries that move clipboard content. Same package name, "wl-clipboard", on
# every distribution that ships it
REQUIRED_BINARIES = ["wl-copy", "wl-paste"]

# How the outer clipboard is watched, best first
METHOD_WAYLAND  = "wayland"   # outer compositor exposes a data control protocol
METHOD_DOORBELL = "x11"       # it does not, but mirrors the clipboard to Xwayland
METHOD_POLL     = "poll"      # neither, so ask once a second

# Seconds to let the watch probe run before deciding it blocked, and seconds to
# let the GTK import probe finish on a slow or cold-cache machine
WATCH_PROBE_TIMEOUT  = 1.0
IMPORT_PROBE_TIMEOUT = 15.0


# Install the bridge and return the autostart lines that launch it
def setup_clipboard(config_dir, mode):
    if mode != 'nested':
        _remove(config_dir, BRIDGE)
        _remove(config_dir, DOORBELL)
        return []
    _require_binaries()
    outer_wl = os.environ.get('WAYLAND_DISPLAY', '')
    outer_x  = os.environ.get('DISPLAY', '')
    if not outer_wl:
        _abort("Nested mode needs a Wayland session to nest inside, but WAYLAND_DISPLAY is not set")
    method = _pick_method(outer_wl, outer_x)
    bridge_path = _install(config_dir, BRIDGE)
    if method == METHOD_DOORBELL:
        _install(config_dir, DOORBELL)
    else:
        _remove(config_dir, DOORBELL)
    print(f"- Clipboard sharing enabled ({_describe(method)})")
    return _autostart_lines(bridge_path, outer_wl, outer_x, method)


# Which route can this outer session actually support
def _pick_method(outer_wl, outer_x):
    if _outer_can_be_watched(outer_wl):
        return METHOD_WAYLAND
    if outer_x and _doorbell_importable():
        return METHOD_DOORBELL
    return METHOD_POLL


# wl-paste --watch blocks forever when the compositor exposes a data control
# protocol, and exits at once when it does not. Timing out is therefore the
# success case, which reads backwards but is the cheapest reliable probe
def _outer_can_be_watched(outer_wl):
    env = dict(os.environ, WAYLAND_DISPLAY=outer_wl)
    try:
        subprocess.run(["wl-paste", "--watch", "true"], env=env, capture_output=True, timeout=WATCH_PROBE_TIMEOUT)
        return False
    except subprocess.TimeoutExpired:
        return True
    except (OSError, subprocess.SubprocessError) as e:
        log_error(f"Clipboard watch probe failed: {e}")
        return False


# The doorbell needs GTK through introspection. Importing does not open a
# display, so this is safe to run before we know the X session is usable
def _doorbell_importable():
    probe = "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk, Gdk"
    try:
        result = subprocess.run([sys.executable, "-c", probe], capture_output=True, timeout=IMPORT_PROBE_TIMEOUT)
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as e:
        log_error(f"Clipboard doorbell probe failed: {e}")
        return False


# Content cannot move without these, so a nested launch stops rather than
# starting a session where copy and paste silently does nothing
def _require_binaries():
    missing = [b for b in REQUIRED_BINARIES if shutil.which(b) is None]
    if missing:
        _abort(f"Clipboard sharing needs {' and '.join(missing)}, install the wl-clipboard package")


# Copy a script into the profile directory and make it executable there.
#
# The sources stay non-executable in the project so nobody is tempted to run
# them by hand, and the copy carries the same banner as the other generated
# files because from the profile directory it behaves like one
def _install(config_dir, name):
    src = LIB_DIR / name
    dst = config_dir / name
    if not src.exists():
        _abort(f"Clipboard script missing from the project: {src}")
    lines = src.read_text().split('\n')
    shebang, body = (lines[0], lines[1:]) if lines and lines[0].startswith('#!') else ('', lines)
    # The source opens its own comment block right after the shebang, so drop
    # that line and let the banner run straight into it
    if body and body[0].strip() == '#':
        body = body[1:]
    banner = [
        "#",
        f"# Auto-generated copy of {name} - DO NOT EDIT MANUALLY",
        "# Replaced on every nested launch, changes made here are lost",
        "#",
    ]
    out = ([shebang] if shebang else []) + banner + body
    dst.write_text('\n'.join(out))
    os.chmod(dst, 0o755)
    print(f"- Generated {dst}")
    return dst


# Standalone profiles keep no clipboard scripts at all
def _remove(config_dir, name):
    stale = config_dir / name
    if stale.exists():
        stale.unlink()
        print(f"- Removed {stale}")


# The outer display names are only knowable out here, because configurator.py
# runs in the outer session and labwc rewrites both for everything it starts
def _autostart_lines(bridge_path, outer_wl, outer_x, method):
    return [
        f"# Clipboard sharing with the outer session ({_describe(method)})",
        f"ZERO_OUTER_WAYLAND_DISPLAY={shlex.quote(outer_wl)} \\",
        f"ZERO_OUTER_DISPLAY={shlex.quote(outer_x)} \\",
        f"ZERO_CLIPBOARD_METHOD={shlex.quote(method)} \\",
        f"{shlex.quote(str(bridge_path))} &",
        "",
    ]


def _describe(method):
    return {
        METHOD_WAYLAND:  "watching the outer compositor directly",
        METHOD_DOORBELL: "outer compositor hides the clipboard, using an X selection listener",
        METHOD_POLL:     "outer compositor cannot be watched, polling once a second",
    }.get(method, method)


def _abort(message):
    log_error(message)
    print(f"Error: {message}")
    sys.exit(1)
