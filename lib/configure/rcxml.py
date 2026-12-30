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
