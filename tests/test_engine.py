import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "py"))
import engine  # noqa: E402
from pytest import approx  # noqa: E402


def call(**request):
    return json.loads(engine.run(json.dumps(request)))


def test_run_rejects_unknown_op():
    out = json.loads(engine.run('{"op":"nope"}'))
    assert out["ok"] is False
    assert out["code"] == "unknown_op"


def test_run_rejects_bad_json():
    out = json.loads(engine.run("{not json"))
    assert out["ok"] is False
    assert out["code"] == "bad_json"


# ---- block 1: clustering as preprocessing

def test_preprocess_matches_notebook():
    out = call(op="preprocess", k=50)
    assert out["ok"] is True
    assert out["baseline_accuracy"] == approx(0.9689, abs=0.001)
    assert out["pipeline_accuracy"] == approx(0.98, abs=0.005)
    expected = 1 - (1 - out["pipeline_accuracy"]) / (1 - out["baseline_accuracy"])
    assert out["error_reduction"] == approx(expected)


def test_preprocess_example_shape():
    out = call(op="preprocess", k=12)
    assert out["ok"] is True
    assert len(out["example"]["image"]) == 64
    assert len(out["example"]["distances"]) == 12
    assert "n_clusters=12" in out["code"]


def test_preprocess_rejects_bad_k():
    for k in (1, 100, "abc", None):
        out = call(op="preprocess", k=k)
        assert out["ok"] is False
        assert out["code"] == "bad_param"
