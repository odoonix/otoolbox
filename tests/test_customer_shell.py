import os
import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-shell"


def create_workspace(path):
    path.mkdir(parents=True)
    subprocess.run(
        ["git", "init", "-q", "-b", "main"], cwd=path, check=True
    )
    (path / "moonsun.env").write_text('export CUSTOMER_NAME="Acme"\n')


def create_shell(path, log):
    path.write_text(
        "#!/bin/bash\n"
        'printf "%s\\n" "$PWD" > "$SHELL_LOG"\n'
        'printf "%s\\n" "$*" >> "$SHELL_LOG"\n'
    )
    path.chmod(0o755)
    return {"SHELL_LOG": str(log)}


def test_opens_shell_directly_in_selected_customer_workspace(tmp_path):
    workspace_root = tmp_path / "workspaces"
    workspace = workspace_root / "workspace_acme"
    create_workspace(workspace)
    shell_log = tmp_path / "shell.log"
    shell = tmp_path / "test-shell"
    environment = os.environ | create_shell(shell, shell_log) | {
        "WORKSPACE_ROOT": str(workspace_root),
        "CUSTOMER_SHELL": str(shell),
    }

    result = subprocess.run(
        ["bash", str(SCRIPT), "acme"],
        env=environment,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert shell_log.read_text().splitlines() == [str(workspace), "-l"]
    assert "ssh " not in SCRIPT.read_text()
    assert "sudo " not in SCRIPT.read_text()


def test_accepts_explicit_workspace_and_shell(tmp_path):
    workspace = tmp_path / "custom-workspace"
    create_workspace(workspace)
    shell_log = tmp_path / "shell.log"
    shell = tmp_path / "test-shell"
    environment = os.environ | create_shell(shell, shell_log)

    result = subprocess.run(
        [
            "bash",
            str(SCRIPT),
            "--workspace",
            str(workspace),
            "--shell",
            str(shell),
        ],
        env=environment,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert shell_log.read_text().splitlines()[0] == str(workspace)
