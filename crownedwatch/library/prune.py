from ..db import opened
from .jobs import drop_source

with opened() as db:
    ids = [row["id"] for row in db.execute("SELECT id FROM node WHERE status='ready' AND file_path IS NOT NULL")]

    for node_id in ids:
        drop_source(db, node_id)

    db.commit()

print(f"pruned {len(ids)} source file(s)")
