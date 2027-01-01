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


# Generate the shutdown script, which labwc runs as the session ends.
# It runs on a clean exit only - Super+Q, the power menu and Ctrl+C all qualify,
# but SIGKILL and a power cut do not, so nothing may depend on it having run.
# The startup wipe in tmpdir.prepare_tmpdir() is what actually guarantees a clean
# scratch directory
def generate_shutdown(config_dir):
    lines = ["#!/bin/bash", "# Auto-generated - DO NOT EDIT MANUALLY", ""]
    lines += shutdown_lines(config_dir)
    shutdown_file = config_dir / "shutdown"
    with open(shutdown_file, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(shutdown_file, 0o755)
    print(f"- Generated {shutdown_file}")


# swaybg command for the desktop background
def _background_lines(config):
    bg = config.get('background', {})
    bg_type  = bg.get('type', 'color')
    bg_value = bg.get('value', '#1a1a1a')
    if bg_type == 'color':
        return [f"swaybg -c '{bg_value}' &"]
    if bg_type != 'image':
        return []
    if Path(bg_value).exists() or bg_value.startswith('/'):
        return [f"swaybg -i '{bg_value}' &"]
    # Try relative to project root
    img_path = PROJECT_ROOT / bg_value
    if img_path.exists():
        return [f"swaybg -i '{img_path}' &"]
    log_error(f"Background image not found: {bg_value}")
    return [
        f"# ERROR: Image not found: {bg_value}",
        f"swaybg -c '#1a1a1a' &  # fallback"
    ]


# Auto-inject resolution setting as first startup program (invisible to user)
def _resolution_lines(config):
    resolution = config.get('screen', {}).get('resolution', '1024x768')
    return [
        f"# Auto-generated: Set resolution to {resolution}",
        'OUTPUT=$(wlr-randr 2>&1 | grep -o "^[^ ]*" | head -n1)',
        'if [ -n "$OUTPUT" ]; then',
        '    # Try native mode first (standalone), fallback to custom mode (nested)',
        f'    (wlr-randr --output "$OUTPUT" --mode {resolution} 2>/dev/null || \\',
        f"     wlr-randr --output \"$OUTPUT\" --custom-mode {resolution}) >> '{log_path()}' 2>&1 &",
        'fi'
    ]


# One waybar instance per panel
def _panel_lines(config, config_dir):
    if 'panels' not in config:
        return []
    panels_config = config.get('panels', [])
    if not isinstance(panels_config, list) or not panels_config:
        return []
    lines = ["# Panels"]
    for panel in panels_config:
        if isinstance(panel, dict) and 'name' in panel:
            panel_name = panel['name']
            config_path = config_dir / "waybar" / f"config-{panel_name}"
            style_path  = config_dir / "waybar" / f"style-{panel_name}.css"
            lines.append(f"waybar -c '{config_path}' -s '{style_path}' &")
    lines.append("")
    return lines


# User's startup programs from config.yaml
def _startup_lines(config):
    # `or []` and not a get() default: config.get('startup', []) hands back the
    # None of an empty `startup:` section, because the key is there. Normally
    # _apply_defaults has already turned that into a list, and this is here so
    # the function does not depend on having been called after it
    startup = config.get('startup') or []
    if not isinstance(startup, list):
        log_error(f"startup must be a list, got {type(startup)}")
        startup = ['foot']
    lines = []
    for program in startup:
        if not isinstance(program, str):
            log_error(f"Skipping invalid startup entry: {program}")
            continue
        # Simple validation - check if command exists
        cmd = program.split()[0] if program else ''
        if cmd and shutil.which(cmd) is None:
            log_error(f"Program not found: {cmd}")
            lines.append(f"# WARNING: {cmd} not found")
        lines.append(f"{program} &")
    return lines