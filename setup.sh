#!/bin/sh
# Local setup: create .venv, install the core requirements, and install the
# nbstripout git filter that keeps notebook outputs out of commits.
# Run from the repository root: sh setup.sh
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv
fi
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
.venv/bin/python -m nbstripout --install

mkdir -p _local/inbox

echo "Setup done."
echo "  Python:  .venv/bin/python"
echo "  Filter:  $(git config --get filter.nbstripout.clean)"
echo "  Tests:   .venv/bin/python -m unittest discover -s tests"
