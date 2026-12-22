"""Start the VS Code Python debugger inside the QA process launched by GDB."""

import importlib
from pathlib import Path
import runpy
import subprocess
import sys


def main():
    qa_script, port, *qa_args = sys.argv[1:]
    extension_dir = subprocess.check_output(
        ["/usr/bin/code", "--locate-extension", "ms-python.debugpy"],
        text=True,
    ).strip()
    bundled_libs = Path(extension_dir) / "bundled" / "libs"
    if not extension_dir or not (bundled_libs / "debugpy" / "__init__.py").is_file():
        raise SystemExit("Install the VS Code Python Debugger extension (ms-python.debugpy).")

    sys.path.insert(0, str(bundled_libs))
    debugpy = importlib.import_module("debugpy")
    sys.path.pop(0)

    host = "127.0.0.1"
    debugpy.configure(subProcess=False)
    debugpy.listen((host, int(port)))
    print(f"Waiting for the Python debugger on {host}:{port}", flush=True)
    debugpy.wait_for_client()

    # Give QA the same argument list and script directory as a direct invocation.
    sys.argv[:] = [qa_script, *qa_args]
    sys.path[0] = str(Path(qa_script).parent)
    runpy.run_path(qa_script, run_name="__main__")


if __name__ == "__main__":
    main()
