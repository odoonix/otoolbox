import os
import pty
import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def script(tmp_path):
    source = Path(__file__).resolve().parents[1] / "bin" / "customer-update-submodule"
    script_path = tmp_path / source.name
    script_path.write_text(source.read_text())
    (tmp_path / "otoolbox-common").write_text(
        "_ot_init() { :; }\n"
        "_ot_log_info() { :; }\n"
        "_ot_log_debug() { :; }\n"
        '_ot_run_as_worker() { printf "<%s>\\n" "$@" >> "$GIT_LOG"; }\n'
        'git() { printf "main\\n"; }\n'
    )
    (tmp_path / "customer-common").write_text(
        'customer_load_working_dir() { CUSTOMER_DIR="$TEST_DIR"; }\n'
        "customer_init_working_dir() { :; }\n"
        "customer_load_env_file() { :; }\n"
        "customer_print_info() { :; }\n"
    )
    return script_path


def run_script(script, arguments, answers=None):
    environment = os.environ | {
        "TEST_DIR": str(script.parent),
        "GIT_LOG": str(script.parent / "git.log"),
    }
    if answers is None:
        return subprocess.run(
            ["bash", str(script), *arguments],
            input="",
            text=True,
            capture_output=True,
            env=environment,
        )
    master, slave = pty.openpty()
    try:
        os.write(master, answers.encode())
        return subprocess.run(
            ["bash", str(script), *arguments],
            stdin=slave,
            text=True,
            capture_output=True,
            env=environment,
            timeout=5,
        )
    finally:
        os.close(master)
        os.close(slave)


def test_options_supply_commit_details(script):
    result = run_script(
        script,
        ["--tag", "FIX", "--task", "MOON-123", "-m", "Fix customer update"],
        "y\n",
    )
    assert result.returncode == 0, result.stderr
    assert (
        "<[FIX][MOON-123] Fix customer update>"
        in (script.parent / "git.log").read_text()
    )
    assert "Tag [" not in result.stderr


def test_missing_details_are_requested_and_invalid_tag_is_retried(script):
    result = run_script(
        script, ["--task", "MOON-42"], "bad\nUP\n  \nUpdate modules\ny\n"
    )
    assert result.returncode == 0, result.stderr
    assert "Invalid tag: bad" in result.stderr
    assert "FIX: issue fixed" in result.stderr
    assert "Moonsun task key:" not in result.stderr
    assert result.stderr.count("Commit message:") == 2
    assert "<[UP][MOON-42] Update modules>" in (script.parent / "git.log").read_text()


@pytest.mark.parametrize("option", ["--tag", "--task", "--message", "-m"])
def test_missing_option_value_fails(script, option):
    result = run_script(script, [option, "--verbose"])
    assert result.returncode == 2
    assert f"Option {option} requires a value." in result.stderr


def test_missing_details_without_terminal_fail(script):
    result = run_script(script, ["--tag", "INIT"])
    assert result.returncode != 0
    assert "Missing TASK_KEY" in result.stderr
    assert not (script.parent / "git.log").exists()
