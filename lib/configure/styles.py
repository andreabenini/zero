#
# Per panel stylesheets
#
import shutil
from .paths import DEFAULTS_DIR


# Marker for the generated section. Everything from here to the end of the
# stylesheet is rewritten on each run, anything above it belongs to the user
SPACER_MARKER = '/* Spacer widgets */'

# Spacer width when the widget doesn't set one
DEFAULT_SPACER_WIDTH = 100


# Ensure panel has a style file, copy from defaults if missing
def ensure_panel_style(config_dir, panel_name):
    waybar_dir = config_dir / "waybar"
    waybar_dir.mkdir(exist_ok=True)
    style_file = waybar_dir / f"style-{panel_name}.css"
    if not style_file.exists():
        shutil.copy2(DEFAULTS_DIR / "waybar" / "style.css", style_file)
        print(f"  Copied style from defaults: style-{panel_name}.css")


# Rewrite the spacer section of a panel's stylesheet
# Widths come from the parsed widget list, as (name, options) tuples
def generate_spacer_css(config_dir, panel_name, parsed_widgets):
    spacers = [
        options.get('width', DEFAULT_SPACER_WIDTH)
        for name, options in parsed_widgets if name == 'spacer'
    ]
    style_file = config_dir / "waybar" / f"style-{panel_name}.css"
    # Drop the previously generated section, keeping the user's own rules
    with open(style_file, 'r') as f:
        content = f.read()
    if SPACER_MARKER in content:
        content = content.split(SPACER_MARKER)[0]
    # Normalise to a single trailing newline, otherwise the blank line that separates the generated section piles up one more on every run
    content = content.rstrip('\n') + '\n'
    with open(style_file, 'w') as f:
        f.write(content)
    if not spacers:
        return
    # Append fresh rules, padding is split evenly on both sides
    css_rules = f"\n{SPACER_MARKER}\n"
    for i, width in enumerate(spacers, start=1):
        css_rules += f"#custom-spacer-{i} {{\n"
        css_rules += f"    padding-left: {width // 2}px;\n"
        css_rules += f"    padding-right: {width // 2}px;\n"
        css_rules += "}\n"
    with open(style_file, 'a') as f:
        f.write(css_rules)