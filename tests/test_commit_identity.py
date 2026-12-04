"""Gate de identidade: scripts/check-commit-identity.sh em repositórios git temporários."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check-commit-identity.sh"
GATE = ("iamalanabreu", "317375711+iamalanabreu@users.noreply.github.com")
WEB = ("GitHub", "noreply@github.com")
OTHER = ("Someone", "someone@example.com")


def git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    return subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True, text=True).stdout


def commit(repo: Path, author=GATE, committer=GATE) -> None:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": author[0],
        "GIT_AUTHOR_EMAIL": author[1],
        "GIT_COMMITTER_NAME": committer[0],
        "GIT_COMMITTER_EMAIL": committer[1],
    }
    git(repo, "commit", "--allow-empty", "-q", "-m", "c", env=env)


def check(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=repo, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    return tmp_path


def test_accepts_gate_identity(repo):
    commit(repo)
    assert check(repo).returncode == 0


def test_rejects_other_author_email(repo):
    commit(repo, author=OTHER)
    result = check(repo)
    assert result.returncode == 1
    assert "someone@example.com" in result.stderr


def test_rejects_other_committer_email(repo):
    commit(repo, committer=OTHER)
    assert check(repo).returncode == 1


def test_accepts_github_web_committer(repo):
    commit(repo, committer=WEB)
    assert check(repo).returncode == 0


def test_rejects_github_web_as_author(repo):
    commit(repo, author=WEB, committer=WEB)
    assert check(repo).returncode == 1


def test_checks_only_unpushed_commits(repo, tmp_path_factory):
    commit(repo, author=OTHER)  # commit antigo, já publicado
    remote = tmp_path_factory.mktemp("remote")
    git(remote, "init", "-q", "--bare")
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-q", "origin", "main")
    git(repo, "checkout", "-q", "-b", "nova")
    commit(repo)
    assert check(repo).returncode == 0
    commit(repo, author=OTHER)
    assert check(repo).returncode == 1


def test_explicit_range(repo):
    commit(repo, author=OTHER)
    base = git(repo, "rev-parse", "HEAD").strip()
    commit(repo)
    assert check(repo, f"{base}..HEAD").returncode == 0
    assert check(repo, "HEAD").returncode == 1


def test_fails_outside_git_repo(tmp_path):
    assert check(tmp_path).returncode != 0
