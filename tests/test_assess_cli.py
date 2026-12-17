import json
from pathlib import Path

from tierra_plus.cli import main

FILE = Path(__file__).parents[1] / "examples/cloud_validation/mini.json"


def test_model_choice_is_conditional_on_adequacy(capsys):
    for limit, expected in [("11.345", "cloudy"), ("0", None)]:
        assert main(["assess", str(FILE), "--max-chi2", limit]) == 0
        result = json.loads(capsys.readouterr().out)
        assert result["choice"] == expected
        assert result["log_margin"] > 1
        assert result["models"]["cloudy"]["withheld"]["Ks"]["error"] < 0


def test_failed_inputs_and_ties(tmp_path, capsys):
    doc = json.loads(FILE.read_text())
    p = tmp_path / "case.json"
    args = ["assess", str(p), "--max-chi2", "50"]
    doc["models"]["clear"] = doc["models"]["cloudy"]
    p.write_text(json.dumps(doc))
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["choice"] is None
    for data in [
        '{"a":1,"a":2}',
        "null",
        json.dumps(dict(doc, bands=["J"] * 3)),
        json.dumps(dict(doc, models={"a": {}, "b": {}})),
    ]:
        p.write_text(data)
        assert main(args) == 2
        assert capsys.readouterr().out == ""
