#!/bin/bash

set -e # Quit on error
cd -- "$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")" >/dev/null

################################################################################

python3 -m pip install -r requirements.txt
