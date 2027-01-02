#!/usr/bin/env bash
#
# Sync the outer Firefox session into the shadow profile. See browser.init.sh.
#
exec bash "$(dirname -- "$0")/browser.init.sh" firefox "$@"
