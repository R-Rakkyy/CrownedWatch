import { $, esc } from "../lib/dom.js"
import { alertError, getJson } from "../lib/api.js"
import { fmt, size } from "../lib/format.js"

const dialog = $("#info")
const body = $("#infobody")

const when = at => new Date(`${at.replace(" ", "T")}Z`).toLocaleString()
const track = t => `${t.n}: ${t.lang}, ${t.codec}${t.channels ? `, ${t.channels}ch` : ""}${t.title ? `, ${t.title}` : ""}`
const kbps = bitrate => bitrate ? `${Math.round(bitrate / 1000)} kb/s` : "?"
const yesNo = value => value === undefined ? "?" : value ? "yes" : "no"

const sourceRows = source => source
    ? [
        ["Source size", size(source.size)],
        ["Source", `${source.container}, ${source.codec} ${source.width}x${source.height}, ${source.fps} fps, ${kbps(source.bitrate)}`],
    ]
    : [["Source", "not recorded (encoded before infos existed)"]]

const metaRows = meta => meta ? [
    ["Duration", fmt(meta.duration)],
    ["Video", meta.video_copied ? "copied from the source" : "re-encoded to H.264"],
    ["Low version", yesNo(meta.low)],
    ...sourceRows(meta.source),
    ["Audio", meta.audio.map(track)],
    ["Subtitles", meta.subtitles.map(track)],
    ["Skipped subtitles", meta.skipped.map(track)],
    ["Chapters", meta.chapters.length],
    ["Fonts", meta.fonts?.length ?? "?"],
] : []

const rows = data => [
    ["ID", data.id],
    ["Name", data.name],
    ["Folder", ["Medias", ...data.folder].join(" / ")],
    ["Status", data.error ? `${data.status}: ${data.error}` : data.status],
    ["Archived", yesNo(data.archived)],
    ["Progress", fmt(data.position)],
    ["Disk", `${size(data.disk.total)} (hls ${size(data.disk.hls)})`],
    ["Source on disk", data.source_file ?? "deleted"],
    ...metaRows(data.meta),
    ["History", data.history.map(h => `${when(h.at)}: ${h.event}${h.user ? ` by ${h.user}` : ""}`)],
]

// an array is one line per item
const cell = value => Array.isArray(value) ? value.map(esc).join("<br>") || "none" : esc(value)

export async function openInfo(id) {
    const data = await getJson(`/api/nodes/${id}/info`).catch(alertError)
    if (!data) return

    body.innerHTML = rows(data).map(([key, value]) => `<dt>${key}</dt><dd>${cell(value)}</dd>`).join("")
    dialog.showModal()
}
