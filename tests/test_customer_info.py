import os
import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-info"


def run(command, cwd=None, **kwargs):
    return subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=True,
        check=True,
        **kwargs,
    )


def create_workspace(root, customer_id, with_config=True):
    workspace = root / f"workspace_{customer_id}"
    workspace.mkdir(parents=True)
    run(["git", "init", "-q", "-b", "main"], workspace)
    run(["git", "config", "user.name", "Test User"], workspace)
    run(["git", "config", "user.email", "test@example.com"], workspace)
    run(["git", "remote", "add", "origin", f"https://example.test/{customer_id}.git"], workspace)
    (workspace / "README.md").write_text(f"{customer_id}\n")
    run(["git", "add", "README.md"], workspace)
    run(["git", "commit", "-qm", "initial"], workspace)
    if with_config:
        (workspace / "moonsun.env").write_text(
            f'export CUSTOMER_NAME="{customer_id.title()}"\n'
            'export CUSTOMER_BRANCH="19.0"\n'
        )
    return workspace


def test_automatically_selects_only_workspace_and_prints_info(tmp_path):
    workspace = create_workspace(tmp_path / "workspaces", "acme")
    result = subprocess.run(
        ["bash", str(SCRIPT), "--workspace-root", str(workspace.parent)],
        env=os.environ,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert "Customer ID     : acme" in result.stdout
    assert "Customer Name   : Acme" in result.stdout
    assert f"Workspace       : {workspace}" in result.stdout
    assert "https://example.test/acme.git" in result.stdout
    assert "sudo" not in SCRIPT.read_text()


def test_lists_multiple_workspaces_and_selects_one(tmp_path):
    root = tmp_path / "workspaces"
    selected = create_workspace(root, "alpha")
    create_workspace(root, "beta")

    result = subprocess.run(
        ["bash", str(SCRIPT), "--workspace-root", str(root)],
        input="\n",
        env=os.environ,
        text=True,
        capture_output=True,
        timeout=5,
    )

    assert result.returncode == 0, result.stderr
    assert "Available customer workspaces:" in result.stderr
    assert "workspace_alpha" in result.stderr
    assert "workspace_beta" in result.stderr
    assert f"Workspace       : {selected}" in result.stdout


def test_reports_missing_customer_configuration(tmp_path):
    root = tmp_path / "workspaces"
    workspace = create_workspace(root, "acme", with_config=False)

    result = subprocess.run(
        ["bash", str(SCRIPT), "acme", "--workspace-root", str(root)],
        env=os.environ,
        text=True,
        capture_output=True,
    )

    assert result.returncode != 0
    assert f"Customer configuration not found: {workspace / 'moonsun.env'}" in result.stderr
    assert "Run customer-config acme" in result.stderr
