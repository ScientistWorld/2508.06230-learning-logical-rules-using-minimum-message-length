#!/bin/bash
set -euo pipefail

cd /home/user

bash scripts/method.sh
python validate.py --compare
