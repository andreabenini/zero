#
# labwc rc.xml updates
#
import xml.etree.ElementTree as ET
from   .logger import log_error


# Focus modes accepted in config.yaml, mapped to labwc <followMouse> values
FOCUS_MODES = {
    'window':      'no',
    'followmouse': 'yes',
}


# Update rc.xml with settings from config.yaml
def update_rc_xml(config, config_dir):
    rc_xml_path = config_dir / "rc.xml"
    if not rc_xml_path.exists():
        log_error(f"rc.xml not found at {rc_xml_path}")
        return
    try:
        tree = ET.parse(rc_xml_path)
        root = tree.getroot()
        screen_config = config.get('screen', {})
        if isinstance(screen_config, dict):
            _set_follow_mouse(root, screen_config.get('focus', 'window'))
        tree.write(rc_xml_path, encoding='utf-8', xml_declaration=True)
        print(f"- Updated rc.xml")
    except Exception as e:
        log_error(f"Failed to update rc.xml: {e}")
        print(f"Error updating rc.xml: {e}")
