# -*- coding: utf-8 -*-
#
# Profile creation and rebuild from a supplied config.yaml
#
import sys
import shutil
import tempfile

from   pathlib import Path


# Build a profile directory around a config.yaml supplied with --config.
# A missing directory is created and seeded. An existing one is wiped and
# rebuilt, which is what makes --config an upgrade when pointed at a profile
# that is already there. Everything except config.yaml comes back from
# defaults/ in ensure_files(), the next step of the pipeline
def seed_profile(config_dir, yaml_path, force=False):
    if config_dir.exists():
        if not _confirm(config_dir, force):
            print("Aborted, nothing was changed.\n")
            sys.exit(1)
        _rebuild(config_dir, yaml_path)
    else:
        print(f"Creating config directory: {config_dir}")
        config_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(yaml_path, config_dir / "config.yaml")
    print(f"- Seeded config.yaml from {yaml_path}")


# Wipe an existing profile and put the supplied config.yaml back in it.
# The yaml is copied out first because it often lives inside the directory
# about to be deleted - that is the upgrade-in-place case
def _rebuild(config_dir, yaml_path):
    tmp_dir  = Path(tempfile.mkdtemp(prefix="zero-profile-"))
    tmp_yaml = tmp_dir / "config.yaml"
    try:
        shutil.copy2(yaml_path, tmp_yaml)
        shutil.rmtree(config_dir)
        config_dir.mkdir(parents=True)
        shutil.copy2(tmp_yaml, config_dir / "config.yaml")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# Ask before wiping an existing profile
# --force skips the question, and a non-interactive stdin is a refusal rather than a guess, 
# so an unattended run never hangs and never destroys anything on its own
def _confirm(config_dir, force):
    if force:
        return True
    if not sys.stdin.isatty():
        print(f"\nDirectory: '{config_dir}'\n    Already exists, and confirmation is impossible: stdin is not a terminal.")
        print("    Pass --force to rebuild it without being asked.\n")
        return False
    print(f"\nDirectory: '{config_dir}'\n    Do you want to rebuild this profile ?")
    print("    This means wiping the dir and seeding it with the config.yaml you supplied\n")
    try:
        reply = input("Do you want to continue ? (y/N): ")
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    print()
    return reply.strip() in ('y', 'Y')