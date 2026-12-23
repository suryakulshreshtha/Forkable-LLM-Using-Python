"""End-to-end: the whole assistant, running against the stand-in server."""
import json

import pytest

from capstone import app
from forkllm import verify
from forkllm.client import SetupError


@pytest.fixture(autouse=True)
def output_in_temp_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "OUTPUT", tmp_path / "output")
    monkeypatch.setattr(verify, "OUTPUT", tmp_path / "output")


def test_build_leaves_finished_files(fake):
    app.main(["build"])
    out = app.OUTPUT
    assert "Build report" in (out / "build-report.md").read_text(encoding="utf-8")
    assert json.loads((out / "test_cases_REQ-001.json").read_text(encoding="utf-8"))["cases"]
    assert (out / "test_cases_REQ-002.md").exists()
    assert list(out.glob("index-sample_spec-*.json"))
    assert fake.sent("/api/create")[0]["model"] == "qa-buddy"


def test_ask_streams_with_sources(fake, capsys):
    app.main(["ask", "When does a password reset link expire?"])
    printed = capsys.readouterr().out
    assert "Sources: sample_spec.md#" in printed


def test_index_is_reused(fake):
    app.main(["index"])
    before = len(fake.sent("/api/embed"))
    app.main(["eval"])
    new_inputs = [t for body in fake.sent("/api/embed")[before:] for t in body["input"]]
    assert new_inputs and all(t.startswith("task: search result") for t in new_inputs)


def test_agent_command(fake, capsys):
    app.main(["agent", "Show REQ-007"])
    assert "7 days" in capsys.readouterr().out


def test_eval_reports_three_metrics(fake, capsys):
    app.main(["eval"])
    printed = capsys.readouterr().out
    for label in ("Hit rate", "MRR", "nDCG"):
        assert label in printed


def test_judge_command_grades_the_answer(fake, capsys):
    import json

    # judge makes two calls: first the answer, then the graded verdict.
    fake.scripted.append({"content": "The link expires after 30 minutes."})
    fake.scripted.append(
        {"content": json.dumps({"grounded": True, "relevant": True, "score": 4, "reason": "ok"})}
    )
    app.main(["judge", "When does a password reset link expire?"])
    assert "score 4/5" in capsys.readouterr().out
    # With no FORKLLM_JUDGE_MODEL, the chat model grades its own answer.
    assert [body["model"] for body in fake.sent("/api/chat")] == ["ministral-3:3b", "ministral-3:3b"]


def test_judge_model_grades_while_the_chat_model_answers(fake, monkeypatch, capsys):
    fake.models.append("gemma4:e4b")
    monkeypatch.setenv("FORKLLM_JUDGE_MODEL", "gemma4:e4b")
    fake.scripted.append({"content": "The link expires after 30 minutes."})
    fake.scripted.append(
        {"content": json.dumps({"grounded": True, "relevant": True, "score": 5, "reason": "ok"})}
    )
    app.main(["judge", "When does a password reset link expire?"])
    assert [body["model"] for body in fake.sent("/api/chat")] == ["ministral-3:3b", "gemma4:e4b"]
    printed = capsys.readouterr().out
    assert "ministral-3:3b: The link expires" in printed
    assert "judged by gemma4:e4b" in printed


def test_a_judge_model_that_is_not_downloaded_is_reported(fake, monkeypatch):
    monkeypatch.setenv("FORKLLM_JUDGE_MODEL", "gemma4:e4b")
    with pytest.raises(SetupError, match="ollama pull gemma4:e4b"):
        app.main(["judge", "When does a password reset link expire?"])


def test_your_own_spec(fake, tmp_path):
    spec = tmp_path / "mine.md"
    spec.write_text("## REQ-010 Export\nA user can export 100 rows.\n", encoding="utf-8")
    app.main(["--spec", str(spec), "tests", "req-010"])
    assert (app.OUTPUT / "test_cases_REQ-010.md").exists()


def test_unknown_requirement(fake):
    with pytest.raises(SetupError, match="Available"):
        app.main(["tests", "REQ-999"])


def test_missing_model_is_explained(fake):
    fake.models = []
    with pytest.raises(SetupError, match="ollama pull ministral-3:3b"):
        app.main(["ask", "anything"])


def test_verify_runs_every_check(fake):
    results = verify.run_checks()
    assert len(results) == 11
    assert not [r for r in results if r[1] == "FAIL"], results
    assert verify.write_report(results).exists()
