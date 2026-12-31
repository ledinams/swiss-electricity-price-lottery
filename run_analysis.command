#!/bin/bash
# Runs the notebooks 02 to 07 on this computer and saves them with all outputs.
# Double-click this file in Finder, or run in the Terminal:  bash run_analysis.command
# Notebook 03 needs the PostgreSQL database (start it first with:  docker compose up -d).
cd "$(dirname "$0")" || exit 1
echo "=============================================================="
echo " The Electricity Price Lottery - analysis (notebooks 02 to 07)"
echo "=============================================================="
FOUND=""
for PY in "$(command -v python3)" "$(command -v python)" /opt/anaconda3/bin/python "$HOME/anaconda3/bin/python" \
          "$HOME/opt/anaconda3/bin/python" /opt/miniconda3/bin/python "$HOME/miniconda3/bin/python" \
          /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  if [ -n "$PY" ] && [ -x "$PY" ] && "$PY" -c "import nbformat, nbclient, ipykernel, pandas, shapely, scipy, statsmodels, sklearn, seaborn, folium" 2>/dev/null; then FOUND="$PY"; break; fi
done
if [ -z "$FOUND" ]; then
  echo "No Python with all required libraries was found."
  echo "Please install them first:  pip install -r requirements.txt"
  exit 1
fi
echo "Python: $FOUND"

if [ ! -f data/raw/elcom_tariffs_h4_2011_2027.csv ]; then
  echo "The raw data are missing. Please run run_data_collection.command first."
  exit 1
fi

NOTEBOOKS="02_data_preparation"
if "$FOUND" -c "import socket, psycopg2; socket.create_connection(('localhost', 5432), 2)" 2>/dev/null; then
  NOTEBOOKS="$NOTEBOOKS 03_database_postgresql"
else
  echo "PostgreSQL is not running on localhost:5432 - notebook 03 is skipped."
  echo "(Start the database with 'docker compose up -d' and run this file again.)"
fi
NOTEBOOKS="$NOTEBOOKS 04_exploratory_data_analysis 05_statistical_tests 06_regression_models 07_clustering"

for NB in $NOTEBOOKS; do
  echo
  "$FOUND" tools/run_notebook.py "notebooks/$NB.ipynb"
  if [ $? -ne 0 ]; then
    echo "FAILED: $NB - please read the error message above, fix the problem and run this file again."
    exit 1
  fi
done
echo
echo "DONE - all notebooks were executed and saved with their outputs."
