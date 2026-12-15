"""The local test cluster script: pinned versions, prerequisites and a delete that asks first.

No cluster is created here: `kind` and `kubectl` are fakes that record how they were called.
"""

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "local-cluster.sh"


def pinned(name: str) -> str:
    match = re.search(rf"^{name}=(\S+)$", SCRIPT.read_text(), re.MULTILINE)
    assert match, f"{name} is not pinned in {SCRIPT.name}"
    return match.group(1)


def lock(name: str) -> dict:
    return json.loads((ROOT / "platform" / name).read_text())


def run(tmp_path: Path, *args: str, stdin: str = "", tools: tuple[str, ...] = ("kind", "kubectl", "docker", "curl")):
    """Run the script with fake tools that only record their arguments."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    calls = tmp_path / "calls.log"
    for tool in tools:
        fake = bin_dir / tool
        fake.write_text(f'#!/bin/sh\necho "{tool} $*" >> "{calls}"\n')
        fake.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "ADAP_CRDS_CACHE": str(tmp_path / "cache"),
    }
    result = subprocess.run(
        ["bash", str(SCRIPT), *args], input=stdin, capture_output=True, text=True, env=env, timeout=30
    )
    return result, calls.read_text() if calls.exists() else ""


def test_the_script_parses():
    subprocess.run(["bash", "-n", str(SCRIPT)], check=True)


def test_argo_cd_is_the_pinned_version():
    assert pinned("ARGOCD_VERSION") == lock("argocd.lock.json")["argocd_version"]


def test_the_node_image_is_the_pinned_kubernetes_minor_and_a_digest():
    image = pinned("KIND_NODE_IMAGE")
    minor = ".".join(lock("kubernetes.lock.json")["kubernetes_version"].split(".")[:2])
    assert image.startswith(f"kindest/node:{minor}.")
    assert re.search(r"@sha256:[0-9a-f]{64}$", image)


def test_every_download_has_a_checksum():
    for name in ("KRO_MANIFEST_SHA256", "ARGOCD_MANIFEST_SHA256"):
        assert re.fullmatch(r"[0-9a-f]{64}", pinned(name))


def test_the_make_targets_call_the_script():
    makefile = (ROOT / "Makefile").read_text()
    for command in ("up", "status", "down"):
        assert re.search(rf"^cluster-{command}:.*## ", makefile, re.MULTILINE)
        assert f"scripts/local-cluster.sh {command}" in makefile


def test_a_missing_tool_is_named_before_anything_runs(tmp_path):
    result, calls = run(tmp_path, "up", tools=("kubectl", "docker", "curl"))
    assert result.returncode != 0
    assert "kind" in result.stderr
    assert calls == ""


def test_down_asks_and_a_no_deletes_nothing(tmp_path):
    result, calls = run(tmp_path, "down", stdin="n\n")
    assert result.returncode != 0
    assert "delete cluster" not in calls


def test_down_with_yes_deletes_only_the_local_cluster(tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "local-argocd.env").write_text("ARGOCD_TOKEN=x\n")
    result, calls = run(tmp_path, "down", "--yes")
    assert result.returncode == 0, result.stderr
    assert "kind delete cluster --name adap-local" in calls
    assert not (cache / "local-argocd.env").exists()


def test_an_unknown_command_shows_the_usage(tmp_path):
    result, _ = run(tmp_path, "destroy-everything")
    assert result.returncode != 0
    assert "usage" in result.stderr.lower()


def test_tokens_are_written_outside_the_repository():
    text = SCRIPT.read_text()
    assert 'ENV_FILE="$CACHE/local-argocd.env"' in text
    assert "umask 077" in text
    assert pinned("CLUSTER") == "adap-local"
