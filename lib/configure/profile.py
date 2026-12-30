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


