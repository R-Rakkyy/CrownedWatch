from pathlib import Path

from .run import run

INTERVAL, COLS, ROWS = 10, 10, 10  # one picture every 10 s, 100 pictures per sheet
WIDTH, HEIGHT = 160, 90


async def thumbnails(out: Path, duration: float) -> dict | None:
    low = out/"low.m3u8"
    fit = f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2"

    for old in out.glob("thumbs_*.jpg"):
        old.unlink()

    try:
        await run(
            "ffmpeg", "-v", "error", "-y", "-skip_frame", "nokey", "-an",
            "-i", str(low if low.exists() else out/"video.m3u8"),
            "-vf", f"fps=1/{INTERVAL},{fit},tile={COLS}x{ROWS}",
            "-q:v", "7", "-start_number", "0", str(out/"thumbs_%d.jpg"),
        )
    except RuntimeError:
        return None

    return {"interval": INTERVAL, "cols": COLS, "rows": ROWS, "width": WIDTH, "height": HEIGHT,
            "count": int(duration/INTERVAL) + 1}
