#
# Error logging
#
import sys


# Where error.log is written for the run in progress. It lives in the profile
# directory, which isn't known until the arguments are parsed, so there is no
# constant to fall back on - cli.main() calls init_log() before anything can log
_log_path = None


# Point the logger at a profile and drop the previous run's log. Called once,
# from cli.main(), ahead of every step that logs
def init_log(config_dir):
    global _log_path
    _log_path = config_dir / "error.log"
    if _log_path.exists():
        _log_path.unlink()


# The absolute path of the current log, for the generated scripts that redirect
# into it. Refuses rather than handing back a path nobody set
def log_path():
    if _log_path is None:
        sys.exit("Internal error: log path read before init_log() set it")
    return _log_path


# Append a message to error.log
def log_error(message):
    with open(log_path(), 'a') as f:
        f.write(f"{message}\n")
