from fastapi import APIRouter, Depends

from ..auth.session import admin
from ..config import MEDIA
from ..db import get_db
from ..status.media_size import walk
from .tree import node
from .view import breadcrumbs, load_meta

router = APIRouter()


@router.get("/nodes/{node_id}/info")
def info(node_id: int, _=Depends(admin), db=Depends(get_db)):
    found_node = node(db, node_id)
    history = db.execute(
        "SELECT event, user, at FROM history WHERE node_id=? ORDER BY id", (node_id,)
    )

    return {
        "id": node_id,
        "name": found_node["name"],
        "folder": [crumb["name"] for crumb in breadcrumbs(db, found_node["parent_id"])],
        "status": found_node["status"],
        "error": found_node["error"],
        "archived": bool(found_node["archived"]),
        "position": found_node["position"],
        "source_file": found_node["file_path"],
        "disk": {"total": walk(MEDIA/str(node_id)), "hls": walk(MEDIA/str(node_id)/"hls")},
        "meta": load_meta(found_node),
        "history": [dict(event) for event in history],
    }
