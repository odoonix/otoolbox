import os
import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-config"


def create_workspace(path):
    (path / ".git").mkdir(parents=True)
    editor_log = path.parent / "editor.log"
    editor = path.parent / "editor"
    editor.write_text(
        "#!/bin/bash\n"
        'test -f "$1" || exit 41\n'
        'printf "%s\\n" "$1" > "$EDITOR_LOG"\n'
    )
    editor.chmod(0o755)
    return editor, editor_log


def test_creates_and_opens_customer_environment_file(tmp_path):
    workspace_root = tmp_path / "workspaces"
    workspace = workspace_root / "workspace_acme"
    editor, editor_log = create_workspace(workspace)
    environment = os.environ | {
        "WORKSPACE_ROOT": str(workspace_root),
        "EDITOR": str(editor),
        "EDITOR_LOG": str(editor_log),
    }
    environment.pop("VISUAL", None)

    result = subprocess.run(
        ["bash", str(SCRIPT), "acme"],
        env=environment,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    env_file = workspace / "moonsun.env"
    assert env_file.is_file()
    assert editor_log.read_text().strip() == str(env_file)
    assert "sudo" not in SCRIPT.read_text()


def test_accepts_explicit_workspace_and_editor(tmp_path):
    workspace = tmp_path / "custom-workspace"
    editor, editor_log = create_workspace(workspace)
    environment = os.environ | {
        "EDITOR_LOG": str(editor_log),
        "VISUAL": "missing-visual-editor",
        "EDITOR": "missing-editor",
    }

    result = subprocess.run(
        [
            "bash",
            str(SCRIPT),
            "--workspace",
            str(workspace),
            "--editor",
            str(editor),
        ],
        env=environment,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert editor_log.read_text().strip() == str(workspace / "moonsun.env")
