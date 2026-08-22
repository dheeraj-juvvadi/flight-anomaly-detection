from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_clock_and_flight_labels_exist():
    markup = (ROOT / "index.html").read_text()
    assert 'id="clock"' in markup and 'id="flight"' in markup


def test_space_and_escape_control_stream_without_clicking():
    script = (ROOT / "app.js").read_text()
    assert "function setRunning(next)" in script
    assert "event.key==='Escape'" in script
    assert "event.key===' '" in script
