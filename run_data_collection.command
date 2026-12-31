#!/bin/bash
# Runs notebook 01 (data collection) on this computer.
# Double-click this file in Finder, or run in the Terminal:  bash run_data_collection.command
cd "$(dirname "$0")" || exit 1
echo "=============================================================="
echo " The Electricity Price Lottery - data collection (notebook 01)"
echo "=============================================================="
FOUND=""
for PY in "$(command -v python3)" "$(command -v python)" /opt/anaconda3/bin/python "$HOME/anaconda3/bin/python" \
          "$HOME/opt/anaconda3/bin/python" /opt/miniconda3/bin/python "$HOME/miniconda3/bin/python" \
          /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  if [ -n "$PY" ] && [ -x "$PY" ] && "$PY" -c "import requests, pandas" 2>/dev/null; then FOUND="$PY"; break; fi
done
if [ -z "$FOUND" ]; then
  echo "No Python with the libraries 'requests' and 'pandas' was found."
  echo "Please install them first:  pip install -r requirements.txt"
  exit 1
fi
echo "Python: $FOUND"
"$FOUND" tools/run_notebook.py notebooks/01_data_collection.ipynb
STATUS=$?
echo
if [ $STATUS -eq 0 ]; then
  echo "DONE - collected files in data/raw:"
  ls data/raw | sed 's/^/   /'
else
  echo "FAILED - please read the error message above, fix the problem and run this file again."
fi
