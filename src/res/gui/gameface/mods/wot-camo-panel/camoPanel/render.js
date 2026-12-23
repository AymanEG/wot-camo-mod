// The panel's markup and how it is filled. Shared by the battle view
// (camoPanel.js, its own window) and the garage widget (camoGarage.js,
// injected into the garage page), and used by the design preview.
//
// Data: the payload built by build_payload() in mod_wot_camo_panel.py:
//   {"name", "camoStill", "camoMoving", "viewRange", "shellSpeed": [m/s],
//    "enemyViewRange", "spotStill": [open, 25%, 50%, 80%], "spotMoving": [...],
//    "kill": [one per shell, or the loaded shell only], "killShell": "AP"|null,
//    "showCover": [bool per cover row], "showTankValues": bool}
// Missing values are null and show "-".
//
// Every id starts with "wcp-" and every lookup is scoped to the panel root,
// because in the garage the panel lives inside the game's own page.

//
// FRAME_HTML and the divider are drawn in battle only (camoBattle.css); the
// garage look hides them (camoPanel.css).
//
// The gear and the "Settings" title belong to the built-in settings view,
// which only the garage shows, and only without Mod Menu (camoGarage.js).

const FRAME_HTML =
    '<div class="wcp-battle-only wcp-glow"></div>' +
    '<div class="wcp-battle-only wcp-frame">' +
    ["edge-t", "edge-b", "edge-l", "edge-r", "corner-tl", "corner-tr", "corner-bl", "corner-br"]
        .map(function (part) { return '<div class="wcp-' + part + '"></div>'; }).join("") +
    '</div>';

const DIVIDER_HTML =
    '<div class="wcp-battle-only wcp-divider">' +
    ["tick-l", "stub-l", "line", "stub-r", "tick-r"]
        .map(function (part) { return '<div class="wcp-' + part + '"></div>'; }).join("") +
    '</div>';

export const PANEL_HTML =
    FRAME_HTML +
    '<div class="wcp-row wcp-header">' +
    '  <span id="wcp-name"></span>' +
    '  <span id="wcp-settings-title">Settings</span>' +
    '  <span class="wcp-right">' +
    '    <span id="wcp-assumption" class="wcp-label wcp-small"></span>' +
    '    <span id="wcp-gear" class="wcp-gear"></span>' +
    '  </span>' +
    '</div>' +
    '<div id="wcp-spot-head" class="wcp-row wcp-t wcp-colhead">' +
    '  <span class="wcp-lab wcp-label wcp-small">Spotted at</span>' +
    '  <span class="wcp-c wcp-label wcp-small">Standing</span>' +
    '  <span class="wcp-c wcp-label wcp-small">Moving</span>' +
    '</div>' +
    [["open", 0], ["25% bush", 1], ["50% bush", 2], ["80% bush", 3]].map(function (row) {
        return '<div id="wcp-cover-' + row[1] + '" class="wcp-row wcp-t wcp-body">' +
            '<span class="wcp-lab wcp-label">' + row[0] + '</span>' +
            '<span id="wcp-spot-still-' + row[1] + '" class="wcp-c wcp-num"></span>' +
            '<span id="wcp-spot-moving-' + row[1] + '" class="wcp-c wcp-num"></span>' +
            '</div>';
    }).join("") +
    DIVIDER_HTML +
    '<div class="wcp-row wcp-kill">' +
    '  <span id="wcp-kill-label" class="wcp-label">Unspotted kill</span>' +
    '  <span id="wcp-kill" class="wcp-num"></span>' +
    '</div>' +
    '<div id="wcp-inputs" class="wcp-inputs">' +
    '  <div class="wcp-row">' +
    '    <span class="wcp-label">Camo</span><span id="wcp-camo" class="wcp-input"></span>' +
    '    <span class="wcp-label">View</span><span id="wcp-view-range" class="wcp-input"></span>' +
    '  </div>' +
    '  <div class="wcp-row">' +
    '    <span id="wcp-speed-label" class="wcp-label">Shells, m/s</span><span id="wcp-shell-speed" class="wcp-input"></span>' +
    '  </div>' +
    '</div>';

function optHtml(name, label) {
    return '<div class="wcp-opt" data-name="' + name + '">' +
        '<span class="wcp-box"><span class="wcp-tick"></span></span>' + label + '</div>';
}

// The built-in settings view (camoGarage.js shows it from the gear).
export const SETTINGS_HTML =
    '<div class="wcp-sec">Spotting rows</div>' +
    '<div class="wcp-pair">' + optHtml("showOpen", "Open") + optHtml("show25", "25% bush") + '</div>' +
    '<div class="wcp-pair">' + optHtml("show50", "50% bush") + optHtml("show80", "80% bush") + '</div>' +
    '<div class="wcp-sec">Panel</div>' +
    optHtml("showTankValues", "Tank values") +
    '<div class="wcp-step"><span>Min. enemy view</span><span class="wcp-stepper">' +
    '<span class="wcp-btn" data-step="-1"><span class="wcp-minus"></span></span><span id="wcp-min-view" class="wcp-val"></span>' +
    '<span class="wcp-btn" data-step="1">+</span></span></div>' +
    '<div class="wcp-hint">Saved straight away. Ctrl + drag moves the panel. ' +
    'With Mod Menu installed, the settings are there instead.</div>';

function missing(value) {
    return value === null || value === undefined || !isFinite(Number(value));
}

// One value or a list: "508 m", "242 / 264 / 191 m".
function joined(values, unit) {
    if (values === null || values === undefined) return "-";
    const list = Array.isArray(values) ? values : [values];
    if (!list.length || list.some(missing)) return "-";
    const text = list.map((v) => Math.round(Number(v))).join(" / ");
    return unit ? text + " " + unit : text;
}

// Fill `root` (the panel element, class "wcp") from `data`; null hides it.
export function render(root, data) {
    if (!root) return;
    const el = (id) => root.querySelector("#wcp-" + id);
    const put = (id, text) => { const node = el(id); if (node) node.textContent = text; };
    if (!data) {
        root.classList.add("wcp-hidden");
        return;
    }
    const shell = data.killShell ? " (" + data.killShell + ")" : "";
    put("name", data.name || "");
    put("assumption", missing(data.enemyViewRange)
        ? "vs CVS" : "vs " + Math.round(data.enemyViewRange) + " m, CVS");
    const show = Array.isArray(data.showCover) ? data.showCover : [];
    let anyCover = false;
    for (let i = 0; el("cover-" + i); i++) {
        const on = show[i] !== false;
        anyCover = anyCover || on;
        el("cover-" + i).style.display = on ? "" : "none";
        const still = Array.isArray(data.spotStill) ? data.spotStill[i] : null;
        const moving = Array.isArray(data.spotMoving) ? data.spotMoving[i] : null;
        put("spot-still-" + i, missing(still) ? "-" : String(Math.round(Number(still))));
        put("spot-moving-" + i, missing(moving) ? "-" : String(Math.round(Number(moving))));
    }
    el("spot-head").style.display = anyCover ? "" : "none";
    put("kill-label", "Unspotted kill" + shell);
    put("kill", joined(data.kill, "m"));
    put("camo", missing(data.camoStill) || missing(data.camoMoving) ? "-"
        : Number(data.camoStill).toFixed(2) + " / " + Number(data.camoMoving).toFixed(2) + "%");
    put("view-range", joined(data.viewRange, "m"));
    put("speed-label", "Shells" + shell + ", m/s");
    put("shell-speed", joined(data.shellSpeed, ""));
    const compact = data.showTankValues === false;
    el("inputs").style.display = compact ? "none" : "";
    if (compact) root.classList.add("wcp-compact"); else root.classList.remove("wcp-compact");
    root.classList.remove("wcp-hidden");
}
