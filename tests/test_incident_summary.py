"""Tests for scripts/incident_summary.py. No Docker or Prometheus needed."""
import importlib.util
import json
import urllib.parse
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[1] / "scripts" / "incident_summary.py"
spec = importlib.util.spec_from_file_location("incident_summary", PATH)
inc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inc)

T0 = inc.parse_time("2026-12-23T07:05:00Z")
WINDOW = ["--start", "2026-12-23T07:05:00Z", "--end", "2026-12-23T07:25:00Z"]
LOGS = [
    '2026-12-23T07:09:50.1Z INFO:     127.0.0.1:1 - "GET /health HTTP/1.1" 200 OK',
    '2026-12-23T07:09:53.0Z INFO:     127.0.0.1:1 - "GET /lab/5xx?token=abc HTTP/1.1" 503 Service Unavailable',
    '2026-12-23T07:09:54.0Z INFO:     172.18.0.2:1 - "GET /metrics HTTP/1.1" 200 OK',
    '2026-12-23T07:17:52.5Z INFO:     127.0.0.1:1 - "GET /lab/5xx HTTP/1.1" 503 Service Unavailable',
]


def alert(name, state, *offsets):
    return {"metric": {"alertname": name, "alertstate": state},
            "values": [[T0 + o, "1"] for o in offsets]}


def fake_prometheus(alerts, share="0.5"):
    def get(url):
        query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["query"][0]
        if query == "ALERTS":
            result = alerts
        elif "sum by (handler)" in query:
            result = [{"metric": {"handler": "/lab/5xx"}, "value": [T0, "950.2"]},
                      {"metric": {"handler": "/health"}, "value": [T0, "0"]}]
        else:
            result = [{"metric": {}, "values": [[T0, "NaN"], [T0 + 15, "0"], [T0 + 30, share]]}]
        return json.dumps({"data": {"result": result}})
    return get


def run(monkeypatch, capsys, get, logs, *extra):
    monkeypatch.setattr(inc, "get", get)
    monkeypatch.setattr(inc, "collect_logs", lambda *a: logs)
    code = inc.main([*WINDOW, "--skip-health", *extra])
    return code, capsys.readouterr().out


def test_episodes_split_on_gaps():
    found = inc.episodes([alert("A", "firing", 0, 15, 30, 300, 315)])
    assert [(e[2] - T0, e[3] - T0) for e in found] == [(0, 30), (300, 315)]


def test_series_stats_ignores_nan():
    rows = [{"values": [[1, "NaN"], [2, "0.1"], [3, "0.4"], [4, "0.2"]]}]
    assert inc.series_stats(rows) == {"start": 0.1, "max": 0.4, "max_at": 3.0, "end": 0.2}
    assert inc.series_stats([{"values": [[1, "NaN"]]}]) is None
    assert inc.series_stats(None) is None


def test_log_facts_skips_metrics_and_query_strings():
    facts = inc.log_facts(LOGS)
    assert (facts["requests"], facts["errors"]) == (3, 2)
    assert facts["paths"] == {"/lab/5xx (503)": 2}
    assert facts["first"] == "2026-12-23T07:09:53Z"
    assert facts["last"] == "2026-12-23T07:17:52Z"


def test_passwords_in_urls_are_masked():
    line = "x | ERROR | app | cannot reach postgresql://user:hunter2@db/x"
    assert "hunter2" not in str(inc.log_facts([line])["messages"])


def test_report_for_5xx_alert(monkeypatch, capsys):
    alerts = [alert("ReliantOpsHigh5xxRate", "pending", 330, 345),
              alert("ReliantOpsHigh5xxRate", "firing", 630, 645)]
    code, text = run(monkeypatch, capsys, fake_prometheus(alerts), LOGS)
    assert code == 0
    assert "ReliantOpsHigh5xxRate: pending from 07:10:30, last seen 07:10:45" in text
    assert "ReliantOpsHigh5xxRate: firing from 07:15:30, last seen 07:15:45" in text
    assert "highest 50.0%" in text
    assert "/lab/5xx (503): 2 of 2" in text
    assert "token=abc" not in text


def test_report_for_latency_alert(monkeypatch, capsys):
    alerts = [alert("ReliantOpsHighLatency", "firing", 600)]
    _, text = run(monkeypatch, capsys, fake_prometheus(alerts, share="0.01"), [])
    assert "Most slow requests were on /lab/5xx" in text
    assert "slow but mostly not failing" in text


def test_report_for_api_down_alert(monkeypatch, capsys):
    alerts = [alert("ReliantOpsAPIDown", "firing", 600)]
    _, text = run(monkeypatch, capsys, fake_prometheus(alerts), [])
    assert "Prometheus could not reach the API" in text
    assert "Runbook: docs/runbooks/api-down.md" in text
    assert "high-latency.md" not in text


@pytest.mark.parametrize("api, expected", [("no answer", False), ("HTTP 200", True)])
def test_postgres_is_blamed_only_if_the_api_answers(api, expected):
    health = {"/health": api, "/health/database": "HTTP 503" if expected else "no answer"}
    data = {"episodes": [("ReliantOpsAPIDown", "firing", 0, 0)], "logs": None, "health": health}
    assert any("Check PostgreSQL first" in text for text in inc.suggest(data)) is expected


def test_every_runbook_exists():
    root = PATH.parents[1]
    assert all((root / path).is_file() for path in inc.RUNBOOKS.values())


def test_database_errors_are_suggested(monkeypatch, capsys):
    logs = ["2026-12-23T07:10:00Z 2026-12-23 07:10:00 | ERROR | reliantops.main | database_health_check_failed"]
    _, text = run(monkeypatch, capsys, fake_prometheus([]), logs)
    assert "1 x error: database_health_check_failed" in text
    assert "Check that PostgreSQL was running" in text


def test_quiet_window(monkeypatch, capsys):
    code, text = run(monkeypatch, capsys, fake_prometheus([]), [])
    assert code == 0
    assert "none pending or firing" in text


def test_missing_sources_are_reported_not_guessed(monkeypatch, capsys):
    def down(url):
        raise OSError("connection refused")
    code, text = run(monkeypatch, capsys, down, None)
    assert code == 1
    assert "Prometheus did not answer" in text
    assert "could not read the container logs" in text


def test_output_never_overwrites(monkeypatch, capsys, tmp_path):
    target = tmp_path / "report.txt"
    get = fake_prometheus([])
    assert run(monkeypatch, capsys, get, [], "--output", str(target))[0] == 0
    before = target.read_text()
    assert run(monkeypatch, capsys, get, [], "--output", str(target))[0] == 1
    assert target.read_text() == before


def test_bad_windows_are_refused():
    with pytest.raises(SystemExit):
        inc.main(["--start", "2026-12-23T07:25:00Z", "--end", "2026-12-23T07:05:00Z"])
    with pytest.raises(SystemExit):
        inc.main(["--start", "2026-12-23T07:05:00"])
