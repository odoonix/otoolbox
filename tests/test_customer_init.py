import os
import shutil
import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "customer-init"


def run(command, cwd=None, **kwargs):
    return subprocess.run(
        command,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=True,
        **kwargs,
    )


def create_repository(path):
    path.mkdir(parents=True)
    run(["git", "init", "-q", "-b", "main"], path)
    run(["git", "config", "user.name", "Test User"], path)
    run(["git", "config", "user.email", "test@example.com"], path)
    (path / "README.md").write_text("test\n")
    run(["git", "add", "."], path)
    run(["git", "commit", "-qm", "initial"], path)


def create_fixture(tmp_path):
    customer = tmp_path / "customer"
    odoo_ai = tmp_path / "odoo-ai"
    workspace = tmp_path / "workspace-source"
    odoo_source = tmp_path / "odoo-source"
    for repository in (customer, odoo_ai, workspace):
        create_repository(repository)
    run(["git", "branch", "19.0"], odoo_ai)

    (odoo_source / "odoo").mkdir(parents=True)
    (odoo_source / "odoo" / "requirements.txt").write_text("# test\n")

    tool_dir = tmp_path / "tools"
    tool_dir.mkdir()
    git_log = tmp_path / "git.log"
    git_wrapper = tool_dir / "git"
    git_wrapper.write_text(
        "#!/bin/bash\n"
        "printf 'SSH=%s CMD=%s\\n' \"${GIT_SSH_COMMAND-}\" \"$*\" >> \"$GIT_LOG\"\n"
        f'exec "{shutil.which("git")}" "$@"\n'
    )
    git_wrapper.chmod(0o755)

    python_wrapper = tool_dir / "python3"
    python_wrapper.write_text(
        "#!/bin/bash\n"
        'if [[ "$1" == "-m" && "$2" == "venv" ]]; then\n'
        '    venv="${@: -1}"\n'
        '    mkdir -p "$venv/bin"\n'
        "    cat > \"$venv/bin/python\" <<'PYTHON'\n"
        "#!/bin/bash\n"
        'printf \'pip=%s\\n\' "$*" >> "$PYTHON_LOG"\n'
        "PYTHON\n"
        '    chmod +x "$venv/bin/python"\n'
        "    exit 0\n"
        "fi\n"
        'printf \'python=%s\\n\' "$*" >> "$PYTHON_LOG"\n'
    )
    python_wrapper.chmod(0o755)

    return {
        "customer": customer,
        "odoo_ai": odoo_ai,
        "workspace": workspace,
        "odoo_source": odoo_source,
        "tool_dir": tool_dir,
        "git_log": git_log,
        "python_log": tmp_path / "python.log",
    }


def run_customer_init(tmp_path, fixture, extra_arguments=()):
    environment = os.environ | {
        "PATH": f"{fixture['tool_dir']}:{os.environ['PATH']}",
        "GIT_LOG": str(fixture["git_log"]),
        "PYTHON_LOG": str(fixture["python_log"]),
        "GIT_ALLOW_PROTOCOL": "file",
        "CUSTOMER_ID": "acme",
        "CUSTOMER_GIT": str(fixture["customer"]),
        "CUSTOMER_WORKSPACE_GIT": str(fixture["workspace"]),
        "WORKSPACE_ROOT": str(tmp_path / "workspaces"),
        "USER_ACCOUNT": "Workspace User",
        "USER_EMAIL": "workspace@example.com",
        "ODOO_SOURCE": str(fixture["odoo_source"]),
        "ODOO_AI_GIT": str(fixture["odoo_ai"]),
        "PYTHON_BIN": str(fixture["tool_dir"] / "python3"),
        "CUSTOM_KEY": "",
    }
    return subprocess.run(
        ["bash", str(SCRIPT), *extra_arguments],
        env=environment,
        text=True,
        capture_output=True,
    )


def test_initializes_workspace_without_ssh_command(tmp_path):
    fixture = create_fixture(tmp_path)

    result = run_customer_init(tmp_path, fixture)

    assert result.returncode == 0, result.stderr
    workspace = tmp_path / "workspaces" / "workspace_acme"
    assert (workspace / "repositories" / "customer-odoo" / ".git").exists()
    assert (workspace / "odoo-ai" / ".git").exists()
    assert (workspace / "repositories" / "odoo").is_symlink()
    assert fixture["python_log"].read_text().count("-m pip install -r") == 1
    assert "SSH= CMD=" in fixture["git_log"].read_text()
    assert "SSH=ssh" not in fixture["git_log"].read_text()


def test_customer_id_option_selects_workspace_name(tmp_path):
    fixture = create_fixture(tmp_path)

    result = run_customer_init(tmp_path, fixture, ["--customer-id", "troya"])

    assert result.returncode == 0, result.stderr
    assert (tmp_path / "workspaces" / "workspace_troya" / ".git").exists()
    assert not (tmp_path / "workspaces" / "workspace_acme").exists()


def test_reuses_existing_submodules_and_uses_custom_key_when_requested(tmp_path):
    fixture = create_fixture(tmp_path)
    environment = os.environ | {
        "GIT_ALLOW_PROTOCOL": "file",
    }
    run(
        [
            "git",
            "submodule",
            "add",
            str(fixture["customer"]),
            "repositories/customer-odoo",
        ],
        fixture["workspace"],
        env=environment,
    )
    run(
        ["git", "submodule", "add", str(fixture["odoo_ai"]), "odoo-ai"],
        fixture["workspace"],
        env=environment,
    )
    run(["git", "commit", "-qam", "add submodules"], fixture["workspace"])

    result = run_customer_init(
        tmp_path,
        fixture,
        ["--ssh-key", str(tmp_path / "customer.key")],
    )

    assert result.returncode == 0, result.stderr
    git_log = fixture["git_log"].read_text()
    assert "CMD=submodule add" not in git_log
    assert "SSH=ssh -i " in git_log
    workspace = tmp_path / "workspaces" / "workspace_acme"
    ssh_command = run(
        ["git", "config", "--local", "--get", "core.sshCommand"], workspace
    ).stdout.strip()
    assert str(tmp_path / "customer.key") in ssh_command
