# -*- coding: utf-8 -*-
#
# Command line entry point
#
import os
import yaml
import argparse
from   pathlib import Path
from   .paths     import PROJECT_ROOT, DEFAULTS_DIR
from   .logger    import init_log
from   .generator import ConfigGenerator


# Parse command line arguments
def parse_arguments():
    parser = argparse.ArgumentParser(description='Zero compositor configuration script', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='''
      Examples:
          %(prog)s --dir ~/zero-config --mode nested
          %(prog)s -d ./my-config --mode standalone
          %(prog)s -d ~/zero-config --mode nested --config ./new-profile.yaml
          ZERO_DIR=~/zero-config %(prog)s --mode nested
          '''
    )
    parser.add_argument('-d', '--dir',    metavar='DIR',  help='Profile directory path (absolute or explicit relative like ./dir or ../dir). Falls back to ZERO_DIR environment variable if not specified.')
    parser.add_argument('-c', '--config', metavar='FILE', help='Build the profile around this config.yaml. The directory is created when missing, or wiped and rebuilt when it already exists. Relative paths resolve against the current directory.')
    parser.add_argument('-m', '--mode',   choices=['standalone', 'nested'], required=True, help='Compositor mode: "standalone" (TTY/login manager) or "nested" (within existing session)')
    parser.add_argument('-f', '--force',  action='store_true', help='Rebuild an existing profile without asking for confirmation. No effect without --config.')
    args = parser.parse_args()
    # Get profile directory: CLI flag takes priority, then env var
    config_dir = args.dir
    if config_dir is None:
        if 'ZERO_DIR' in os.environ:
            config_dir = os.environ['ZERO_DIR']
        else:
            parser.error("Profile directory required via --dir/-d flag or ZERO_DIR environment variable")
    # Validate path format (must be absolute or explicit relative)
    if not (config_dir.startswith('/') or config_dir.startswith('./') or config_dir.startswith('../')):
        parser.error(f"Profile path must be absolute or explicit relative (./dir or ../dir). Got: {config_dir}")
    # Convert to Path object, relative paths hang off the project root
    path = Path(config_dir)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    path = path.resolve()
    # Forbid using defaults directory, or anything inside it. --config wipes the
    # profile directory, so this refusal now protects the templates from deletion
    # rather than just from being written over
    if path == DEFAULTS_DIR or DEFAULTS_DIR in path.parents:
        parser.error(f"Cannot use {path} as profile directory. This would overwrite default templates. Create your own profile directory.")
    # Validate the supplied config.yaml before anything is created or deleted
    yaml_path = None
    if args.config:
        yaml_path = Path(args.config).expanduser()
        if not yaml_path.is_absolute():
            yaml_path = Path.cwd() / yaml_path
        yaml_path = yaml_path.resolve()
        if not yaml_path.is_file():
            parser.error(f"Config file not found: {yaml_path}")
        try:
            with open(yaml_path, 'r') as f:
                yaml.safe_load(f)
        except Exception as e:
            parser.error(f"Failed to parse {yaml_path}: {e}")
    return path, args.mode, yaml_path, args.force


def main():
    # Parse first: error.log sits in the profile directory, so there is nothing to
    # point the logger at, and nothing to clear, until the arguments name a profile
    config_dir, mode, yaml_path, force = parse_arguments()
    # Open a fresh log for this run, before any step that can write to it
    init_log(config_dir)
    print(f"- Using config directory: {config_dir}")
    print(f"- Mode: {mode}")
    # Create generator and run configuration pipeline
    generator = ConfigGenerator(config_dir, mode, yaml_path, force)
    generator.run()