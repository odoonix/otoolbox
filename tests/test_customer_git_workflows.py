import os
import pty
import subprocess
from pathlib import Path


PULL_SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-pull"
PUSH_SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-push"


def run(command, cwd=None, **kwargs):
    return subprocess.run(
        command,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=True,
        **kwargs,
    )


def configure_repository(repository):
    run(["git", "config", "user.name", "Test User"], repository)
    run(["git", "config", "user.email", "test@example.com"], repository)


def create_remote_repository(path):
    run(["git", "init", "--bare", "-q", str(path)])


def create_customer_remotes(tmp_path):
    module = tmp_path / "module"
    module.mkdir()
    run(["git", "init", "-q", "-b", "main"], module)
    configure_repository(module)
    (module / "module.txt").write_text("initial\n")
    run(["git", "add", "."], module)
    run(["git", "commit", "-qm", "initial module"], module)

    module_remote = tmp_path / "module-remote.git"
    create_remote_repository(module_remote)
    run(["git", "remote", "add", "origin", str(module_remote)], module)
    run(["git", "push", "-qu", "origin", "main"], module)
    run(["git", "--git-dir", str(module_remote), "symbolic-ref", "HEAD", "refs/heads/main"])

    workspace_seed = tmp_path / "workspace-seed"
    workspace_seed.mkdir()
    run(["git", "init", "-q", "-b", "main"], workspace_seed)
    configure_repository(workspace_seed)
    run(
        ["git", "submodule", "add", "-q", str(module_remote), "module"],
        workspace_seed,
        env=os.environ | {"GIT_ALLOW_PROTOCOL": "file"},
    )
    (workspace_seed / "moonsun.env").write_text('export CUSTOMER_NAME="Acme"\n')
    run(["git", "add", "."], workspace_seed)
    run(["git", "commit", "-qm", "initial workspace"], workspace_seed)

    workspace_remote = tmp_path / "workspace-remote.git"
    create_remote_repository(workspace_remote)
    run(["git", "remote", "add", "origin", str(workspace_remote)], workspace_seed)
    run(["git", "push", "-qu", "origin", "main"], workspace_seed)
    run(
        ["git", "--git-dir", str(workspace_remote), "symbolic-ref", "HEAD", "refs/heads/main"]
    )

    workspace_root = tmp_path / "workspaces"
    workspace_root.mkdir()
    workspace = workspace_root / "workspace_acme"
    run(
        [
            "git",
            "clone",
            "-q",
            "--recurse-submodules",
            str(workspace_remote),
            str(workspace),
        ],
        env=os.environ | {"GIT_ALLOW_PROTOCOL": "file"},
    )
    configure_repository(workspace)
    configure_repository(workspace / "module")

    return {
        "module": module,
        "module_remote": module_remote,
        "workspace_seed": workspace_seed,
        "workspace_remote": workspace_remote,
        "workspace_root": workspace_root,
        "workspace": workspace,
    }


def test_customer_pull_updates_workspace_submodules(tmp_path):
    fixture = create_customer_remotes(tmp_path)
    (fixture["module"] / "module.txt").write_text("updated\n")
    run(["git", "add", "module.txt"], fixture["module"])
    run(["git", "commit", "-qm", "update module"], fixture["module"])
    run(["git", "push", "-q"], fixture["module"])

    run(
        ["git", "submodule", "update", "--remote"],
        fixture["workspace_seed"],
        env=os.environ | {"GIT_ALLOW_PROTOCOL": "file"},
    )
    run(["git", "add", "."], fixture["workspace_seed"])
    run(["git", "commit", "-qm", "update module pointer"], fixture["workspace_seed"])
    run(["git", "push", "-q"], fixture["workspace_seed"])

    environment = os.environ | {
        "WORKSPACE_ROOT": str(fixture["workspace_root"]),
        "GIT_ALLOW_PROTOCOL": "file",
    }
    result = subprocess.run(
        ["bash", str(PULL_SCRIPT), "acme"],
        env=environment,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert (fixture["workspace"] / "module" / "module.txt").read_text() == "updated\n"


def test_customer_push_pushes_submodule_commit_and_pointer(tmp_path):
    fixture = create_customer_remotes(tmp_path)
    module = fixture["workspace"] / "module"
    run(["git", "checkout", "-q", "main"], module)
    (module / "module.txt").write_text("pushed from workspace\n")
    run(["git", "add", "module.txt"], module)
    run(["git", "commit", "-qm", "workspace module change"], module)

    environment = os.environ | {
        "WORKSPACE_ROOT": str(fixture["workspace_root"]),
        "GIT_ALLOW_PROTOCOL": "file",
    }
    master, slave = pty.openpty()
    try:
        os.write(master, b"y\n")
        result = subprocess.run(
            [
                "bash",
                str(PUSH_SCRIPT),
                "acme",
                "--tag",
                "UP",
                "--task",
                "MOON-123",
                "-m",
                "Update module",
            ],
            stdin=slave,
            env=environment,
            text=True,
            capture_output=True,
            timeout=10,
        )
    finally:
        os.close(master)
        os.close(slave)

    assert result.returncode == 0, result.stderr
    assert run(["git", "--git-dir", str(fixture["module_remote"]), "show", "main:module.txt"]).stdout == "pushed from workspace\n"
    assert run(
        ["git", "--git-dir", str(fixture["workspace_remote"]), "log", "-1", "--format=%s", "main"]
    ).stdout.strip() == "[UP][MOON-123] Update module"
