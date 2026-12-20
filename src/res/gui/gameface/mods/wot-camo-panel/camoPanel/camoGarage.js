// WoT Camo Panel, garage widget. Injected into the garage page by OpenWG
// (openwg_gameface.gf_mod_inject, see mod_wot_camo_panel.py), the way the
// MoE Calculator mod shows its garage bar: it lives and dies with the garage
// page, so there is no window of our own to keep alive.
//
// Our model is exposed on the host sub-view as "wotCamoPanel":
// - "data": JSON {"visible": bool, "panel": payload (render.js) or null,
//            "pos": [x, y, viewportW, viewportH] or null,
//            "legacy": [fx, fy]  (old window position, fractions of free space)}
// - "rev": push counter, bumped on every push.
// - "setPosition": command, {x, y, w, h} after a Ctrl + drag.
import { ModelObserver } from "../../libs/model.js";
import { PANEL_HTML, render } from "./render.js";

const NAME = "WotCamoPanel";
const PROP = "wotCamoPanel";
const observer = ModelObserver(NAME);

// The old window was 256 x 256 with the panel 10 in and 4 down.
const OLD_SURFACE = 256, OLD_LEFT = 10, OLD_TOP = 4;

// Wulf wraps nested view models as {value: ...}.
function unwrap(x) {
    return x && x.value !== undefined ? x.value : x;
}

function ourModel(model) {
    return unwrap(model && model[PROP]);
}

function invokeCommand(name, arg) {
    try {
        const vm = observer.model && observer.model[PROP];
        let host = null;
        if (vm && typeof vm[name] === "function") host = vm;
        else {
            const inner = unwrap(vm);
            if (inner && typeof inner[name] === "function") host = inner;
        }
        if (!host) { console.error("[wot-camo-panel] command missing: " + name); return; }
        host[name](arg || {});
    } catch (e) {
        console.error("[wot-camo-panel] command failed: " + name, e);
    }
}

let root = null;
let dragging = false;

function ensureRoot() {
    if (root) return root;
    root = document.createElement("div");
    root.id = "wcp-garage";
    root.className = "wcp wcp-hidden";
    root.innerHTML = PANEL_HTML;
    document.body.appendChild(root);
    installDrag();
    return root;
}

function clampTo(viewW, viewH, x, y) {
    const r = root.getBoundingClientRect();
    return [Math.max(0, Math.min(viewW - r.width, x)), Math.max(0, Math.min(viewH - r.height, y))];
}

function place(data) {
    if (dragging) return;
    const w = window.innerWidth || 0, h = window.innerHeight || 0;
    let x, y;
    if (data.pos && data.pos.length === 4) {
        // Saved in px with the viewport it was saved at; rescale if that changed.
        const px = data.pos[0], py = data.pos[1], pw = data.pos[2], ph = data.pos[3];
        x = pw && w ? px * w / pw : px;
        y = ph && h ? py * h / ph : py;
    } else if (data.legacy) {
        x = data.legacy[0] * (w - OLD_SURFACE) + OLD_LEFT;
        y = data.legacy[1] * (h - OLD_SURFACE) + OLD_TOP;
    } else {
        return;
    }
    const at = clampTo(w, h, x, y);
    root.style.left = Math.round(at[0]) + "px";
    root.style.top = Math.round(at[1]) + "px";
}

let lastRev = null;

function update(model) {
    const vm = ourModel(model);
    lastRev = vm ? vm.rev : null;
    let data = null;
    try {
        data = vm && vm.data ? JSON.parse(vm.data) : null;
    } catch (e) {
        data = null;
    }
    const el = ensureRoot();
    if (!data || !data.visible || !data.panel) {
        render(el, null);
        return;
    }
    render(el, data.panel);
    place(data);
}

// The garage page may hold back the "data changed" event until it next
// redraws (idle garage); check the push counter so updates still land.
function poll() {
    const vm = ourModel(observer.model);
    if (vm && vm.rev !== lastRev) update(observer.model);
}

// Ctrl + drag. Listen on the document in the capture phase and claim only a
// mouse down that landed on our panel, so other mods' widgets are untouched.
function installDrag() {
    document.addEventListener("mousedown", function (e) {
        if (!root || root.classList.contains("wcp-hidden")) return;
        if (!e.ctrlKey || e.button !== 0 || !root.contains(e.target)) return;
        e.stopImmediatePropagation();
        e.preventDefault();
        const r0 = root.getBoundingClientRect();
        const offX = e.clientX - r0.left, offY = e.clientY - r0.top;
        dragging = true;
        root.classList.add("wcp-dragging");
        const onMove = function (ev) {
            const at = clampTo(window.innerWidth || 0, window.innerHeight || 0,
                ev.clientX - offX, ev.clientY - offY);
            root.style.left = Math.round(at[0]) + "px";
            root.style.top = Math.round(at[1]) + "px";
        };
        const onUp = function () {
            document.removeEventListener("mousemove", onMove, true);
            document.removeEventListener("mouseup", onUp, true);
            dragging = false;
            root.classList.remove("wcp-dragging");
            const r = root.getBoundingClientRect();
            invokeCommand("setPosition", {
                x: Math.round(r.left), y: Math.round(r.top),
                w: window.innerWidth || 0, h: window.innerHeight || 0,
            });
        };
        document.addEventListener("mousemove", onMove, true);
        document.addEventListener("mouseup", onUp, true);
    }, true);
}

engine.whenReady.then(() => {
    observer.onUpdate(update);
    observer.subscribe();
    update(observer.model);
    setInterval(poll, 250);
});
