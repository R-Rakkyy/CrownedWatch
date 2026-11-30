import { $, esc } from "../../lib/dom.js"
import { state } from "../state.js"

const details = viewer => viewer.audio === undefined ? ""
    : `<small>audio ${esc(viewer.audio)} · subs ${esc(viewer.sub)} · volume ${viewer.volume}% · ${esc(viewer.quality)}</small>`

const row = viewer =>
    `<div class="viewer"><b>${esc(viewer.name)}</b>${viewer.stalled ? " (waiting)" : ""}${details(viewer)}</div>`

export function paintViewers() {
    $("#viewers").hidden = !state.party?.media_id
    $("#viewer-list").innerHTML = (state.party?.viewers ?? []).map(row).join("") || "<small>Nobody.</small>"
}
