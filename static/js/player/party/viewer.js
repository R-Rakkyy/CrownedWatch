import { video } from "../elements.js"
import { state } from "../state.js"
import { label } from "../tracks/labels.js"
import { send } from "./socket.js"

const REPORT_MS = 2000

function qualityText() {
    const hls = state.hls
    const level = hls?.levels?.[hls.currentLevel]
    if (!level) return "-"

    return hls.autoLevelEnabled ? `Auto (${level.height}p)` : `${level.height}p`
}

function snapshot() {
    const audio = state.audioTracks[state.hls.audioTrack]
    const sub = state.subTracks[state.currentSub]

    return {
        type: "viewer",
        audio: audio ? label(audio) : "-",
        sub: sub ? label(sub) : "off",
        volume: video.muted ? 0 : Math.round(video.volume * 100),
        quality: qualityText(),
    }
}

setInterval(() => {
    if (!state.hls) return

    const report = JSON.stringify(snapshot())
    if (report === state.viewerSent) return

    send(JSON.parse(report))
    state.viewerSent = report
}, REPORT_MS)
