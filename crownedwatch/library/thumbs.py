import asyncio
import json

from ..config import MEDIA
from ..db import opened
from ..pipeline.thumbnails import thumbnails
from .view import load_meta


async def main():
    with opened() as db:
        rows = db.execute("SELECT id, name, meta FROM node WHERE status='ready' AND archived=0 AND meta IS NOT NULL").fetchall()

        for row in rows:
            meta = load_meta(row)

            if "thumbs" in meta:
                continue

            print(row["name"], flush=True)
            meta["thumbs"] = await thumbnails(MEDIA/str(row["id"])/"hls", meta["duration"])
            db.execute("UPDATE node SET meta=? WHERE id=?", (json.dumps(meta), row["id"]))
            db.commit()


asyncio.run(main())
