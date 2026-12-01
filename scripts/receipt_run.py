"""Run one command and keep a gzip receipt: python receipt_run.py <receipt.json.gz> <input file> -- <command ...>"""
import sys

import _paths  # noqa: F401
from prt import integrity

if __name__ == "__main__":
    receipt, data, sep, *cmd = sys.argv[1:]
    assert sep == "--" and cmd
    rec = integrity.run_with_receipt(cmd, receipt, cwd=_paths.PKG, timeout=3600, inputs=[data])
    sys.stdout.write(rec["stdout"][-4000:])
    sys.stderr.write(rec["stderr"][-4000:])
    sys.exit(0 if rec["returncode"] == 0 else 1)
