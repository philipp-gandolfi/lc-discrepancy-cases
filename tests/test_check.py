import json
from pathlib import Path

import pytest

from lc_cases.check import check, from_dict
from lc_cases.cli import main, scenarios


@pytest.mark.parametrize("scenario", scenarios(), ids=lambda s: s["id"])
def test_each_scenario_finds_exactly_what_it_expects(scenario: dict[str, object]) -> None:
    found = [f.rule for f in check(*from_dict(scenario))]  # type: ignore[arg-type]
    assert found == scenario["expected"]


def test_day_21_is_still_in_time() -> None:
    s = scenarios()[0]
    s["presentation"]["presented"] = "2027-03-31"  # type: ignore[index]
    assert check(*from_dict(s)) == []
    s["presentation"]["presented"] = "2027-04-01"  # type: ignore[index]
    assert [f.rule for f in check(*from_dict(s))] == ["LC-02"]


def test_check_command_exit_codes(tmp_path: Path) -> None:
    clean, late = scenarios()[0], scenarios()[1]
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps(clean))
    b.write_text(json.dumps(late))
    assert main(["check", str(a)]) == 0
    assert main(["check", str(b)]) == 1


def test_demo_runs(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "S-15" in capsys.readouterr().out
