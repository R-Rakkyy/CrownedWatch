import re

from pathlib import Path

SLACK_SECONDS, SLACK_SHARE = 3.0, 0.02  # duration tolerance: the larger of the two


def problems(out: Path, duration: float) -> list[str]:
    found = [f"missing {name}" for name in ("master.m3u8", "meta.json") if not (out/name).is_file()]

    for playlist in out.glob("*.m3u8"):
        text = playlist.read_text()
        files = re.findall(r'^#EXT-X-MAP:URI="([^"]+)"', text, re.M)
        files += [line for line in text.splitlines() if line and not line.startswith("#")]

        if not files:
            found.append(f"{playlist.name} has no segment")

        found += [f"bad {each}" for each in files if not (out/each).is_file() or not (out/each).stat().st_size]

        if playlist.name == "video.m3u8" and duration:
            seconds = sum(float(value) for value in re.findall(r"^#EXTINF:([\d.]+)", text, re.M))

            if abs(seconds - duration) > max(SLACK_SECONDS, SLACK_SHARE*duration):
                found.append(f"video lasts {seconds:.0f}s, source {duration:.0f}s")

    return found
