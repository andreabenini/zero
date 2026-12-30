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
