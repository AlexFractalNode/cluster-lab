import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "py"))
import engine  # noqa: E402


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
