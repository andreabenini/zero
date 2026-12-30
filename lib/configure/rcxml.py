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


# Write <focus><followMouse> into the tree, creating the elements if needed
def _set_follow_mouse(root, focus_mode):
    if focus_mode not in FOCUS_MODES:
        log_error(f"Invalid focus mode: {focus_mode}, using 'window'")
        print(f"Warning: Invalid focus mode '{focus_mode}', using 'window'")
        focus_mode = 'window'
    focus_elem = root.find('focus')
    if focus_elem is None:
        focus_elem = ET.SubElement(root, 'focus')
    follow_mouse_elem = focus_elem.find('followMouse')
    if follow_mouse_elem is None:
        follow_mouse_elem = ET.SubElement(focus_elem, 'followMouse')
    follow_mouse_elem.text = FOCUS_MODES[focus_mode]