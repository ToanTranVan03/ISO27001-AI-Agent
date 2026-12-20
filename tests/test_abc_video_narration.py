import json
from pathlib import Path


def test_video_captions_fit_preserved_three_trial_timeline():
    data = json.loads(
        (Path(__file__).resolve().parents[1] / "docs/abc-video-narration-1220.json").read_text(
            encoding="utf-8"
        )
    )
    end = 0
    for start, stop, text in data["cues"]:
        assert end <= start < stop <= data["duration_seconds"]
        assert text.strip() and "\n\n" not in text
        assert not any(start < boundary < stop for boundary in (210, 300))
        end = stop
    assert end == 468.2
