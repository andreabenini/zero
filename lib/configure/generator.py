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
