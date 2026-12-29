"""Run notebooks from top to bottom and store their output.

    python tools/run_notebooks.py notebooks/regression            # a folder
    python tools/run_notebooks.py notebooks/estimation/*.ipynb    # single files
    python tools/run_notebooks.py --check notebooks               # run, compare the printed text, save nothing

Every notebook starts in its own folder with a fresh kernel. A cell that raises an
error or writes a warning stops the run with exit code 1.
"""

import argparse
import sys
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
from traitlets.config import Config


def printed(notebook):
    """The text output of each code cell, without figures and memory addresses."""
    result = []
    for cell in notebook.cells:
        if cell.cell_type == "code":
            result.append("".join(o.text for o in cell.outputs if o.output_type == "stream"))
    return result


def run(path, check):
    notebook = nbformat.read(path, as_version=4)
    before = printed(notebook)
    notebook.metadata.kernelspec = {"display_name": "Python 3", "language": "python", "name": "python3"}
    with tempfile.TemporaryDirectory() as sockets:  # sockets in a private folder, no open port
        config = Config({"KernelManager": {"transport": "ipc", "ip": f"{sockets}/kernel"}})
        folder = {"metadata": {"path": path.parent}}
        client = NotebookClient(notebook, timeout=120, kernel_name="python3", resources=folder, config=config)
        try:
            client.execute()
        except CellExecutionError as error:
            return f"error: {error}"
    for number, cell in enumerate(notebook.cells, 1):
        cell.metadata.pop("execution", None)  # time stamps would change with every run
        for output in cell.get("outputs", []):
            if output.get("name") == "stderr":
                return f"cell {number} warns: {output.text.strip()[:300]}"
    if check:
        return "" if printed(notebook) == before else "the printed text has changed"
    nbformat.write(notebook, path)
    return ""


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--check", action="store_true", help="compare the output instead of saving it")
    options = parser.parse_args()
    files = []
    for path in options.paths:
        files += sorted(path.rglob("*.ipynb")) if path.is_dir() else [path]
    failed = 0
    for path in files:
        if ".ipynb_checkpoints" in path.parts:
            continue
        problem = run(path.resolve(), options.check)
        failed += bool(problem)
        print(f"{path}: {problem or 'ok'}", flush=True)
    print(f"{len(files)} notebook(s), {failed} with problems")
    return failed > 0


if __name__ == "__main__":
    sys.exit(main())
