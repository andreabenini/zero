# -*- coding: utf-8 -*-
#
# autostart and shutdown script generation
#
import os
import shutil
from   pathlib    import Path
from   .paths     import PROJECT_ROOT
from   .logger    import log_error, log_path
from   .clipboard import setup_clipboard
from   .tmpdir    import shutdown_lines


# Generate autostart from config.yaml
def generate_autostart(config, config_dir, mode):
    lines = ["#!/bin/bash", "# Auto-generated from config.yaml - DO NOT EDIT MANUALLY", ""]
    lines += _background_lines(config)
    lines.append("")
    lines.append("# Startup programs")
    lines += _resolution_lines(config)
    lines.append("")
    lines += _panel_lines(config, config_dir)
    lines += setup_clipboard(config_dir, mode)
    lines += _startup_lines(config)
    autostart_file = config_dir / "autostart"
    with open(autostart_file, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(autostart_file, 0o755)
    print(f"- Generated {autostart_file}")
