# -*- coding: utf-8 -*-
#
# Configuration pipeline
#
from .config    import ensure_files, write_mode, write_environment, validate_xml, load_config
from .profile   import seed_profile
from .rcxml     import update_rc_xml
from .panels    import generate_waybar
from .tmpdir    import prepare_tmpdir
from .autostart import generate_autostart, generate_shutdown


# Generates labwc configuration from user's config directory
class ConfigGenerator:
    # Class Constructor
    def __init__(self, config_dir, mode, yaml_path=None, force=False):
        self.config_dir = config_dir
        self.config     = None
        self.mode       = mode
        self.yaml_path  = yaml_path
        self.force      = force

    # Public API - main configuration pipeline
    def run(self):
        # Only with --config: build the directory around the supplied config.yaml
        # before the rest of the pipeline sees it
        if self.yaml_path:
            seed_profile(self.config_dir, self.yaml_path, self.force)
        ensure_files(self.config_dir)
        write_mode(self.config_dir, self.mode)
        write_environment(self.config_dir)
        validate_xml(self.config_dir)
        self.config = load_config(self.config_dir)
        update_rc_xml(self.config, self.config_dir)
        if 'panels' in self.config:
            generate_waybar(self.config, self.config_dir, self.mode)
        # Past every step that can abort, so an aborted launch never destroys
        # the scratch directory on its way out
        prepare_tmpdir(self.config_dir)
        generate_autostart(self.config, self.config_dir, self.mode)
        generate_shutdown(self.config_dir)
        print("- Configuration completed\n")
