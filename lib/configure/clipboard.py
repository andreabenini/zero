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

