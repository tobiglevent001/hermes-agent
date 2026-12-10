"""A ``file://`` plugin source must reach git as a native path on Windows.

On native Windows the MSYS git re-parses its argv, so a ``file:///C:/repo`` clone is
seen as ``/C:/repo`` and fails with "'/C:/repo' does not appear to be a git
repository" — the failure is the reason ~74 ``tests/hermes_cli/test_plugins*`` cases
fail in a git-bash-launched session and pass in a clean one (#167176).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def git_plumbing():
    from hermes_cli import plugins_cmd_git

    return plugins_cmd_git


@pytest.mark.platforms("any")
def test_drive_file_url_becomes_a_native_path_on_windows(git_plumbing, monkeypatch):
    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", True)

    assert git_plumbing._git_transport_url("file:///C:/src/demo-plugin") == "C:/src/demo-plugin"


@pytest.mark.platforms("any")
def test_percent_encoded_file_url_is_decoded_on_windows(git_plumbing, monkeypatch):
    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", True)

    assert git_plumbing._git_transport_url("file:///C:/my%20plugins/demo") == "C:/my plugins/demo"


@pytest.mark.platforms("any")
def test_file_url_server_becomes_a_unc_path_on_windows(git_plumbing, monkeypatch):
    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", True)

    assert git_plumbing._git_transport_url("file://build-server/share/demo") == "//build-server/share/demo"


@pytest.mark.platforms("any")
def test_file_url_is_left_alone_off_windows(git_plumbing, monkeypatch):
    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", False)

    assert git_plumbing._git_transport_url("file:///C:/src/demo-plugin") == "file:///C:/src/demo-plugin"


@pytest.mark.platforms("any")
@pytest.mark.parametrize("url", [
    "https://github.com/NousResearch/hermes-labs-plugins",
    "git@github.com:NousResearch/hermes-labs-plugins.git",
    "ssh://git@github.com/NousResearch/hermes-labs-plugins.git",
])
def test_network_urls_are_untouched_on_windows(git_plumbing, monkeypatch, url):
    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", True)

    assert git_plumbing._git_transport_url(url) == url


@pytest.mark.platforms("any")
def test_clone_hands_git_the_native_path_for_a_file_url(git_plumbing, monkeypatch, tmp_path):
    """The clone argv is what breaks in a git-bash session, so assert on it directly."""
    from hermes_cli import plugins_cmd as pc

    monkeypatch.setattr(git_plumbing, "_IS_WINDOWS", True)
    seen: list[tuple[str, ...]] = []

    def fake_run(git_exe, target, *args, **kwargs):
        seen.append(args)
        return subprocess.CompletedProcess(args=args, returncode=0, stdout="", stderr="")

    monkeypatch.setattr(pc, "_resolve_git_executable", lambda: "git")
    monkeypatch.setattr(pc, "_clone_timeout_seconds", lambda: 60)
    monkeypatch.setattr(pc, "_run_plugin_git", fake_run)
    monkeypatch.setattr(pc, "_git_head_revision", lambda repo, git_exe: "deadbeef")

    head = git_plumbing._clone_plugin_repo(tmp_path / "demo", "file:///C:/src/demo-plugin", None)

    assert head == "deadbeef"
    assert seen, "the clone never reached git"
    clone_argv = seen[0]
    assert "C:/src/demo-plugin" in clone_argv
    assert not any(arg.startswith("file://") for arg in clone_argv)
