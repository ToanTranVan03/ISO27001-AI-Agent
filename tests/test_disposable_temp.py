import json
import os
import subprocess
import sys
from pathlib import Path

from scripts.check_disposable import temporary_environment


def test_child_can_create_temporary_files_in_run_output(tmp_path):
    original = {name: os.environ.get(name) for name in ("TEMP", "TMP", "TMPDIR")}
    output = tmp_path / "demo output"
    environment = os.environ | temporary_environment(output)
    result = subprocess.run(
        [sys.executable, "-c", (
            "import json,tempfile; "
            "f=tempfile.TemporaryFile(); f.write(b'demo'); f.seek(0); "
            "print(json.dumps({'directory':tempfile.gettempdir(),'data':f.read().decode()}))"
        )],
        env=environment, check=True, capture_output=True, text=True,
    )
    observed = json.loads(result.stdout)
    assert Path(observed["directory"]).resolve() == (output / "tmp").resolve()
    assert observed["data"] == "demo"
    assert {name: os.environ.get(name) for name in original} == original
