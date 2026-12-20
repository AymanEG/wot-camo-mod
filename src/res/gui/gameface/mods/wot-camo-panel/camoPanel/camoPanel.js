// WoT Camo Panel, battle view (its own window). Root model CamoPanelModel:
// - "data": JSON built by build_payload() in mod_wot_camo_panel.py (fields
//   in render.js), or "" when there is nothing to show.
// - "dragStart": a command. Ctrl + left mouse down on the panel calls it, and
//   Python then moves the window with the cursor until the button is released.
// The garage uses camoGarage.js instead (injected into the garage page).
import { ModelObserver } from "../../libs/model.js";
import { PANEL_HTML, render } from "./render.js";

const observer = ModelObserver();
const panel = document.getElementById("wcp-panel");
panel.innerHTML = PANEL_HTML;

function update(model) {
    let data = null;
    try {
        data = model && model.data ? JSON.parse(model.data) : null;
    } catch (error) {
        data = null;
    }
    render(panel, data);
}

// Call a Python command on the root model. Wulf exposes commands as callables
// that take one map argument; where they sit can differ across builds.
function invokeCommand(name) {
    const model = observer.model;
    const host = model && typeof model[name] === "function" ? model
        : model && model.value && typeof model.value[name] === "function" ? model.value
        : null;
    if (!host) {
        console.error("[wot-camo-panel] command missing: " + name);
        return;
    }
    host[name]({});
}

panel.addEventListener("mousedown", (event) => {
    if (!event.ctrlKey || event.button !== 0) return;
    event.preventDefault();
    event.stopPropagation();
    invokeCommand("dragStart");
});

engine.whenReady.then(() => {
    observer.onUpdate(update);
    observer.subscribe();
    update(observer.model);
});
