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
