import { $ } from "../../lib/dom.js"
import { fmt } from "../../lib/format.js"
import { clamp } from "../../lib/math.js"
import { seekbar } from "../elements.js"
import { state } from "../state.js"
import { chapterIndex } from "./chapters.js"
import { timeAt } from "./seek-position.js"

function paintThumb(time) {
    const { interval, cols, rows, width, height, count } = state.thumbs
    const index = Math.min(Math.floor(time / interval), count - 1)
    const perSheet = cols * rows
    const cell = index % perSheet
    const image = $("#tipimg")

    image.hidden = false
    image.style.width = `${width}px`
    image.style.height = `${height}px`
    image.style.backgroundImage = `url(/media/${state.id}/thumbs_${Math.floor(index / perSheet)}.jpg)`
    image.style.backgroundPosition = `-${(cell % cols) * width}px -${Math.floor(cell / cols) * height}px`
}

export function showTip(event) {
    const rect = seekbar.getBoundingClientRect()
    const time = timeAt(event)
    const chapter = state.chapters[chapterIndex(time)]
    const tip = $("#tip")

    tip.hidden = false
    tip.style.left = `${clamp(event.clientX - rect.left, 0, rect.width)}px`
    if (state.thumbs) paintThumb(time)
    $("#tiptext").textContent = fmt(time) + (chapter ? ` · ${chapter.title}` : "")
}

export const hideTip = () => { $("#tip").hidden = true }
