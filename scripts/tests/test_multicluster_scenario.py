"""Check spoke-only lifecycle scripts without contacting a cluster."""

import os
from pathlib import Path
import subprocess

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[2]
SCENARIO = ROOT / "evals/scenarios/multicluster/failing_api_alert"


@pytest.fixture
def environment(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("oc", "make"):
        stub = bin_dir / name
        stub.write_text(
            '#!/bin/bash\n'
            'printf "%s|%s|%s\\n" "${0##*/}" "$KUBECONFIG" "$*" >> "$EVENT_LOG"\n'
        )
        stub.chmod(0o755)
    spoke = tmp_path / "spoke config"
    spoke.write_text("stub kubeconfig\n")
    return {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "KUBECONFIG": str(tmp_path / "hub"),
        "SPOKE_KUBECONFIG": str(spoke),
        "EVENT_LOG": str(tmp_path / "events"),
    }


@pytest.mark.parametrize("action,targets", [("setup", ["deploy", "break"]), ("cleanup", ["cleanup"])])
def test_lifecycle_uses_spoke_and_preserves_parent_hub(environment, action, targets):
    result = subprocess.run(
        ["bash", "-c", 'bash "$1" && printf "%s" "$KUBECONFIG"', "test", str(SCENARIO / f"{action}.sh")],
        env=environment, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == environment["KUBECONFIG"]
    events = Path(environment["EVENT_LOG"]).read_text().splitlines()
    spoke = environment["SPOKE_KUBECONFIG"]
    lab = ROOT / "labs/payments-api-failure"
    hub = environment["KUBECONFIG"]
    hub_views = [
        f"oc|{hub}|get managedclusters -o jsonpath={{range .items[*]}}{{.metadata.name}}{{\"\\n\"}}{{end}}"
    ] if action == "cleanup" else []
    assert events == hub_views + [f"oc|{spoke}|whoami"] + [f"make|{spoke}|-C {lab} {target}" for target in targets]


@pytest.mark.parametrize("action", ["setup", "cleanup"])
@pytest.mark.parametrize("invalid", ["missing", "relative", "nonexistent", "directory"])
def test_invalid_spoke_config_fails_before_cluster_access(environment, action, invalid, tmp_path):
    if invalid == "missing":
        environment.pop("SPOKE_KUBECONFIG")
    else:
        environment["SPOKE_KUBECONFIG"] = {
            "relative": "spoke.yaml",
            "nonexistent": str(tmp_path / "absent"),
            "directory": str(tmp_path),
        }[invalid]
    result = subprocess.run(
        ["bash", str(SCENARIO / f"{action}.sh")],
        env=environment, capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "SPOKE_KUBECONFIG" in result.stderr
    assert not Path(environment["EVENT_LOG"]).exists()


def test_multicluster_definition_and_selection():
    conversations = yaml.safe_load((SCENARIO / "evals-ols-chat.yaml").read_text())
    assert len(conversations) == 1
    assert conversations[0]["conversation_group_id"] == SCENARIO.name
    assert conversations[0]["tag"] == ["multicluster"]
    for action in ("setup", "cleanup"):
        assert os.access(SCENARIO / f"{action}.sh", os.X_OK)
    result = subprocess.run(
        ["make", "eval-ols-chat", "TAG=multicluster", "PREVIEW=1"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "multicluster/failing_api_alert" in result.stdout
