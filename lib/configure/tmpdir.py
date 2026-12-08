# -*- coding: utf-8 -*-
#
# Per-session scratch directory
#
import shutil
from   .logger import log_error

# Name of the scratch directory inside the profile. 
# This is the name that gets deleted on every launch, so it is deliberately fixed rather than configurable
TMP_DIRNAME = "tmp"


# Wipe and recreate <profile>/tmp.
#
# Runs late in the pipeline, after everything that can abort a launch, so a
# profile that fails validation still has the previous session's contents when
# the compositor refuses to start.
#
# Mode 0700 is set explicitly rather than inherited. The profile directory is
# world readable, and this one is meant to hold session data - browser profiles
# among them - that nobody else on the machine should be able to read
def prepare_tmpdir(config_dir):
    tmp_dir = config_dir / TMP_DIRNAME
    try:
        # A symlink is unlinked, never followed, so a 'tmp' pointing somewhere
        # else loses the link and not whatever sits at the other end
        if tmp_dir.is_symlink() or (tmp_dir.exists() and not tmp_dir.is_dir()):
            tmp_dir.unlink()
        elif tmp_dir.is_dir():
            shutil.rmtree(tmp_dir)
        tmp_dir.mkdir(parents=True)
        tmp_dir.chmod(0o700)
    except OSError as e:
        # A scratch directory isn't worth refusing to start over. But whatever
        # is still in there is the last session's, credentials included, so this
        # is said out loud rather than only logged
        log_error(f"Could not reset {tmp_dir}: {e}")
        print(f"Warning: could not reset {tmp_dir}")
        print(f"    It may still hold data from the last session")
        return
    print(f"- Reset {tmp_dir}")


# Lines contributed to the generated shutdown script.
#
# The path is written out literally rather than as "$ZERO_PROFILE/tmp". The
# variable would be unset if the script were ever run outside a session, and
# that expands the command to a delete of /tmp
def shutdown_lines(config_dir):
    tmp_dir = config_dir / TMP_DIRNAME
    return [
        "# Scratch directory, dropped when the session ends",
        f"rm -rf -- '{tmp_dir}'"
    ]