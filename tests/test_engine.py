import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "py"))
import engine  # noqa: E402
import pytest  # noqa: E402
from pytest import approx  # noqa: E402

# Reference platforms for the notebook's exact numbers: CPython on Windows and Pyodide
# (the browser). The logistic regression's L-BFGS iterates depend on the BLAS/libm build, so
# on other platforms a borderline test prediction can flip (GitHub's Linux runner: 0.9111
# instead of 0.9156 for partial pct=20). Such tests are skipped there with this reason, and a
# platform-independent test checks the structure instead.
REFERENCE_PLATFORM = sys.platform in ("win32", "emscripten")
reference_only = pytest.mark.skipif(
    not REFERENCE_PLATFORM,
    reason=f"exact notebook number is only reproducible on CPython/Windows and Pyodide, not on {sys.platform} "
           "(different BLAS/libm changes the L-BFGS result); see docs/ZAHLEN.md",
)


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


# ---- block 2: semi-supervised learning

def test_semi_random():
    out = call(op="semi", stage="random", pct=20)
    assert out["ok"] is True
    assert out["accuracy"] == approx(0.8333, abs=0.0005)
    assert out["n_labeled"] == 50
    assert out["n_human_labels"] == 50
    assert out["propagated_label_accuracy"] is None


def test_semi_representatives():
    out = call(op="semi", stage="representatives", pct=20)
    assert out["accuracy"] == approx(0.9133, abs=0.0005)
    assert out["n_labeled"] == 50
    assert len(out["representatives"]) == 50
    assert all(len(img) == 64 for img in out["representatives"])


def test_semi_full():
    _, _, y_train, _ = engine.load_split()
    out = call(op="semi", stage="full", pct=20)
    assert out["accuracy"] == approx(0.9289, abs=0.0005)
    assert out["n_labeled"] == len(y_train)


@reference_only
def test_semi_partial_20():
    out = call(op="semi", stage="partial", pct=20)
    assert out["accuracy"] == approx(0.9156, abs=0.0005)
    assert out["propagated_label_accuracy"] == approx(0.9863, abs=0.0005)


def test_semi_partial_20_structure():
    # platform-independent: same 291 training points, labels almost all right,
    # and partial propagation does not beat full propagation (precision 3)
    partial = call(op="semi", stage="partial", pct=20)
    full = call(op="semi", stage="full", pct=20)
    assert partial["n_labeled"] == 291
    assert partial["propagated_label_accuracy"] > 0.95
    assert 0.89 < partial["accuracy"] < full["accuracy"]


def test_semi_partial_100_equals_full():
    full = call(op="semi", stage="full", pct=20)
    partial = call(op="semi", stage="partial", pct=100)
    assert partial["accuracy"] == full["accuracy"]
    assert partial["n_labeled"] == full["n_labeled"]


def test_semi_partial_5_keeps_every_cluster():
    out = call(op="semi", stage="partial", pct=5)
    assert out["ok"] is True
    assert out["n_labeled"] >= 50


def test_semi_rep_labels_are_true_labels():
    _, _, y_train, _ = engine.load_split()
    idx = engine.representative_idx()
    out = call(op="semi", stage="representatives", pct=20)
    assert out["representative_labels"] == [int(v) for v in y_train[idx]]


def test_semi_rep_labels_match_notebook_cell_124():
    notebook = [9, 2, 6, 0, 1, 7, 9, 4, 5, 1, 9, 6, 1, 0, 1, 2, 7, 1, 7, 2,
                1, 5, 9, 8, 8, 3, 5, 3, 2, 4, 8, 0, 7, 6, 2, 8, 3, 9, 0, 3,
                1, 7, 2, 3, 4, 7, 1, 2, 8, 4]
    out = call(op="semi", stage="representatives", pct=20)
    assert out["representative_labels"] == notebook


def test_semi_rejects_bad_params():
    assert call(op="semi", stage="foo", pct=20)["code"] == "bad_param"
    assert call(op="semi", stage="partial", pct=4)["code"] == "bad_param"
    assert call(op="semi", stage="partial", pct=101)["code"] == "bad_param"


# ---- block 3: digits without labels

def test_unsupervised_k10_matches_notebook():
    out = call(op="unsupervised", k=10)
    assert out["ok"] is True
    assert out["accuracy"] == approx(0.7440, abs=0.0005)
    assert len(out["centers"]) == 10
    assert all(len(c) == 64 for c in out["centers"])
    assert len(out["cluster_digit"]) == 10


def test_unsupervised_confusion_total():
    out = call(op="unsupervised", k=10)
    assert len(out["confusion"]) == 10
    assert all(len(row) == 10 for row in out["confusion"])
    assert sum(map(sum, out["confusion"])) == 1797


def test_unsupervised_confusions():
    out = call(op="unsupervised", k=10)
    conf = out["confusion"]
    # rows = true digit, columns = assigned digit. No cluster gets the digit 9, so the
    # largest confusion is 9 -> 3 (144 images); 1 -> 8 (99) is the second largest.
    assert 9 not in out["cluster_digit"]
    assert conf[9][3] == 144
    assert conf[1][8] == 99


def test_unsupervised_more_clusters_help():
    assert call(op="unsupervised", k=30)["accuracy"] > call(op="unsupervised", k=10)["accuracy"]


def test_unsupervised_rejects_bad_k():
    for k in (9, 31):
        out = call(op="unsupervised", k=k)
        assert out["ok"] is False
        assert out["code"] == "bad_param"


def test_preprocess_best_k_beats_baseline():
    # Notebook cell 113 reports 0.9867 for k=77; Pyodide reproduces it, native CPython gives
    # 0.9844 or 0.9867 depending on scipy/BLAS/threads (one test image flips). So only the
    # statement of the slide is tested here; the exact value is checked in the browser.
    out = call(op="preprocess", k=77)
    assert out["pipeline_accuracy"] > out["baseline_accuracy"]
    assert out["pipeline_accuracy"] == approx(0.9856, abs=0.0015)
