"""Execute a Jupyter notebook from the command line and save it with all outputs.

Usage:  python tools/run_notebook.py notebooks/01_data_collection.ipynb

If the Jupyter libraries are not installed, the code cells are executed as a plain
Python script instead (the data are collected, but no outputs are stored in the notebook).
"""
import json
import os
import sys
from pathlib import Path

path = Path(sys.argv[1]).resolve()
os.chdir(path.parent)

try:
    import nbformat
    from nbclient import NotebookClient
    nb = nbformat.read(path, as_version=4)
    print(f'Executing {path.name} with Jupyter (this can take 2-3 minutes) ...', flush=True)
    NotebookClient(nb, timeout=1800, kernel_name='python3').execute()
    nbformat.write(nb, path)
    print(f'Notebook executed and saved with outputs: {path.name}')
except ImportError:
    print(f'Jupyter libraries not found - executing the code cells of {path.name} as script ...', flush=True)
    nb = json.loads(path.read_text(encoding='utf-8'))
    env = {'__name__': '__main__'}
    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            exec(compile(''.join(cell['source']), path.name, 'exec'), env)
    print('Code cells executed (notebook outputs were not stored).')
