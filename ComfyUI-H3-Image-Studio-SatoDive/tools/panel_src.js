// ---------------------------------------------------------------------------
// H3 Image Studio panels: Pictures · Prompt Studio · Sampler · Output (SatoDive Ashmo look)
// Every listener is owned by its node and removed in onRemoved (tab switches / deletes never leave stale copies).
// Panels find each other through the graph links, never through globals.
// ---------------------------------------------------------------------------

const EXTRA_STYLE = `
.h3is > .h3is-card, .h3is > .h3is-brand, .h3is > details { flex-shrink: 0; }
.h3is-card > * { flex-shrink: 0; }
/* the node decides the size: a grow card fills what is left, its big box flexes from 0 - content never pushes */
.h3is-card.grow { flex: 1 1 auto; min-height: 0; }
.h3is-card.grow > .h3is-gbox { flex: 1 1 0; min-height: 150px; }
.h3is-card.grow > textarea.h3is-gbox { min-height: 130px; resize: none; }
.h3is-strip.h3is-gbox { overflow-y: auto; }
.h3is-stage { position: relative; display: block; overflow: hidden; min-height: 180px; }
.h3is .h3is-stage > img, .h3is .h3is-stage > .h3is-cmp, .h3is .h3is-stage > .h3is-sbs {
  position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; object-fit: contain; }
.h3is .h3is-stage > img { cursor: zoom-in; }
.h3is-stage > .h3is-preview-empty { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }
.h3is-modeseg button { padding: 8px 6px; font-size: 12.5px; }
.h3is-seg button { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.h3is-strip { display: grid; grid-template-columns: repeat(auto-fill, minmax(104px, 1fr)); gap: 7px; align-content: start; }
.h3is-tile { background: var(--inset); border: 1px solid var(--line); border-radius: 6px; overflow: hidden;
  display: flex; flex-direction: column; position: relative; transition: opacity .12s, border-color .12s; }
.h3is-tile.used { border-color: rgba(59,130,246,.55); }
.h3is-tile.unused { opacity: .45; }
.h3is-tile .th { height: 92px; display: flex; align-items: center; justify-content: center; background: #101216; }
.h3is-tile .th img { max-width: 100%; max-height: 92px; object-fit: contain; display: block; }
.h3is-tile .th .sock { color: var(--mut); font-size: 11px; text-align: center; padding: 6px; }
.h3is-tile .cap { display: flex; flex-direction: column; align-items: flex-start; gap: 1px; padding: 4px 6px; min-width: 0; }
.h3is-tile .cap b { font: 600 10.5px/1.1 ui-monospace, Consolas, monospace; color: var(--blue-hi); white-space: nowrap; }
.h3is-tile .cap span { max-width: 100%; font-size: 10.5px; color: var(--mut); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.h3is-tile .tools { display: flex; gap: 2px; padding: 0 4px 4px; }
.h3is-sizerow { display: flex; align-items: center; gap: 4px; padding: 0 6px 4px; font-size: 10.5px; color: var(--mut); }
.h3is .h3is-sizerow select.h3is-size { flex: 1; min-width: 0; padding: 1px 4px; font-size: 11px; height: 22px; }
.h3is-tile .tools button { flex: 1; background: #2b2f3a; color: var(--text); border: 1px solid var(--line); border-radius: 4px;
  font-size: 11px; padding: 1px 0; cursor: pointer; }
.h3is-tile .tools button:hover { background: #343947; }
.h3is-drop { border: 1px dashed var(--line-hi); border-radius: 6px; padding: 8px; text-align: center; color: var(--dim); font-size: 11.5px; }
.h3is-drop.over { border-color: var(--blue); color: var(--blue-hi); background: rgba(59,130,246,.08); }
.h3is-chips { display: flex; flex-wrap: wrap; gap: 4px; }
.h3is-chip { background: #2b2f3a; border: 1px solid var(--line-hi); color: var(--text); border-radius: 4px; padding: 2px 7px;
  font: 500 11px/1.3 ui-monospace, Consolas, monospace; cursor: pointer; }
.h3is-chip:hover { border-color: var(--blue); }
.h3is-progress { height: 4px; background: var(--inset); border-radius: 3px; overflow: hidden; }
.h3is-progress i { display: block; height: 100%; width: 0%; background: linear-gradient(90deg, var(--blue), var(--green-hi)); transition: width .2s; }
.h3is-cmp { overflow: hidden; }
.h3is .h3is-cmp img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; max-height: none; }
.h3is-cmp .top { clip-path: inset(0 0 0 var(--cut, 50%)); }
.h3is-cmp .bar { position: absolute; top: 0; bottom: 0; left: var(--cut, 50%); width: 2px; background: #fff; box-shadow: 0 0 6px #000; pointer-events: none; }
.h3is-cmp .lab { position: absolute; top: 6px; font: 600 10.5px/1 system-ui; padding: 3px 6px; border-radius: 4px; background: rgba(0,0,0,.55); color: #fff; }
.h3is-sbs { display: flex; gap: 4px; }
.h3is-sbs-cell { position: relative; flex: 1 1 0; min-width: 0; height: 100%; }
.h3is .h3is-sbs-cell img { position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; object-fit: contain; }
.h3is-sbs-cell .lab { position: absolute; top: 6px; left: 6px; font: 600 10.5px/1 system-ui; padding: 3px 6px; border-radius: 4px; background: rgba(0,0,0,.55); color: #fff; }
.h3is details > summary { cursor: pointer; color: var(--mut); font-size: 11.5px; }
`;
if (!document.getElementById(CSS_ID + "-x")) {
  const st = document.createElement("style");
  st.id = CSS_ID + "-x";
  st.textContent = EXTRA_STYLE;
  document.head.appendChild(st);
}

const CLS = { pics: "H3ImagePictures_SatoDive", prompt: "H3ImagePromptStudio_SatoDive", sampler: "H3ImageSampler_SatoDive", output: "H3ImageOutput_SatoDive" };
const MODES = [
  ["Text to image", "Text → Image", "Write a prompt. Pictures are ignored unless the prompt names them (<Picture N>)."],
  ["Edit (pictures)", "Edit", "Picture 1 is edited; the canvas keeps its shape. Other pictures join when the prompt names them."],
  ["Character swap", "Character Swap", "Picture 1 = the scene, Picture 2 = the character. The Sampler renders with swap_model (the swap LoRA)."],
];
const MODE_MIN = { "Text to image": 0, "Edit (pictures)": 1, "Character swap": 2 };
const RATIOS = { "1:1": [1, 1], "4:5": [4, 5], "5:4": [5, 4], "3:4": [3, 4], "4:3": [4, 3], "2:3": [2, 3], "3:2": [3, 2],
  "9:16": [9, 16], "16:9": [16, 9], "21:9": [21, 9] };
const DIMS = {};                                   // picture file -> [w, h] (filled by the Pictures panel thumbnails)
const snap32 = (v) => Math.max(32, Math.round(v / 32) * 32);
const ratioSize = (rw, rh, mp) => { const s = Math.sqrt((mp * 1048576) / (rw * rh)); return [snap32(rw * s), snap32(rh * s)]; };
// same as engine.fit_size: the 32-px grid size closest to the photo's aspect at ~mp (whole picture, no crop)
function fitSize(w, h, mp) {
  const target = mp * 1048576, r = w / h;
  let best = null;
  for (const win of [0.12, 0.25, 0.40]) {
    for (let cw = 32; cw <= 16384; cw += 32) {
      const ch = snap32(cw / r);
      if (ch > 16384) continue;
      const dev = (cw * ch) / target - 1;
      if (Math.abs(dev) > win) continue;
      const err = Math.round(Math.abs(cw / ch / r - 1) * 10000) / 10000;
      if (!best || err < best[0] || (err === best[0] && Math.abs(dev) < best[1])) best = [err, Math.abs(dev), cw, ch];
    }
    if (best && best[0] <= 0.005) break;
  }
  if (!best) { const s = Math.sqrt(target / (w * h)); return [snap32(w * s), snap32(h * s)]; }
  return [best[2], best[3]];
}
const clampSide = ([w, h]) => { const m = Math.max(w, h); if (m <= 16384) return [w, h, false];
  const s = 16384 / m; return [Math.floor((w * s) / 32) * 32, Math.floor((h * s) / 32) * 32, true]; };
const viewURL = (name, type = "input", sub = "") => {
  const parts = String(name).split("/"); const fn = parts.pop(); const sf = sub || parts.join("/");
  return api.apiURL(`/view?filename=${encodeURIComponent(fn)}&subfolder=${encodeURIComponent(sf)}&type=${type}`);
};
const namedPictures = (txt) => Math.max(0, ...[...String(txt || "").matchAll(/<\s*Picture\s+(\d+)\s*>/gi)].map((m) => +m[1]));
const wval = (node, n, d) => { const w = getWidget(node, n); return w && w.value !== undefined ? w.value : d; };
const filesOf = (picsNode) => picsNode ? String(wval(picsNode, "picture_files", "")).split("\n").map((s) => s.trim()).filter((s) => s && !s.startsWith("#")) : [];

// ---- graph lookups (by links; follows reroutes)
function inputNode(node, name) {
  const i = (node.inputs || []).findIndex((x) => x.name === name);
  if (i < 0 || node.inputs[i].link == null) return null;
  let n = node.getInputNode ? node.getInputNode(i) : null;
  for (let hop = 0; n && hop < 4 && (n.type === "Reroute" || n.comfyClass === "Reroute"); hop++) n = n.getInputNode?.(0);
  return n || null;
}
function outputNodes(node, slot = 0) {
  try { return node.getOutputNodes?.(slot) || []; } catch { return []; }
}
const findDown = (node, cls, slot = 0) => outputNodes(node, slot).find((n) => n.comfyClass === cls) || null;
const promptOfSampler = (s) => (s ? inputNode(s, "prompt") : null);
const picsOfPrompt = (p) => (p ? inputNode(p, "pictures_in") : null);
const samplerOfOutput = (o) => (o ? inputNode(o, "image") : null);
const socketSlots = (picsNode) => {
  const out = {};
  for (const inp of picsNode?.inputs || []) { const m = /^images\.image_(\d+)$/.exec(inp.name || ""); if (m && inp.link != null) out[+m[1]] = true; }
  return out;
};

// ---- per-node listener ownership + a cross-panel "something changed" signal
function own(node) {
  if (node._h3isOwn) return node._h3isOwn;
  const subs = [];
  const o = node._h3isOwn = {
    on(target, ev, fn, opts) { target.addEventListener(ev, fn, opts); subs.push(() => target.removeEventListener(ev, fn, opts)); },
    add(fn) { subs.push(fn); },
    count: () => subs.length,
    dispose() { while (subs.length) { try { subs.pop()(); } catch {} } node._h3isOwn = null; },
  };
  const origRemoved = node.onRemoved;
  node.onRemoved = function () { o.dispose(); origRemoved?.apply(this, arguments); };
  return o;
}
const PING = "h3is:changed";
const ping = () => window.dispatchEvent(new CustomEvent(PING));
let _h3isTrack = null;
function track() {                                // ComfyUI's change tracker = what saves / tab switches / undo see
  clearTimeout(_h3isTrack);
  _h3isTrack = setTimeout(() => { try { app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.captureCanvasState?.(); } catch {} }, 120);
}
function setW(node, name, v) { setWidget(node, name, v); ping(); track(); }
// A typed field is stored on every keystroke (not only on Enter / leaving the field): minimising, Run or ✨ Enhance
// right after typing always use what is in the box. Leaving the field cleans the value (clamp / round).
function liveField(el, node, name, opts = {}) {
  const read = () => {
    if (opts.text) return el.value;
    const v = Number(el.value);
    return el.value.trim() === "" || !Number.isFinite(v) ? null : v;
  };
  const commit = (final) => {
    let v = read();
    if (v === null) { if (final) el.value = wval(node, name, el.value); return; }
    if (!opts.text) {
      if (opts.int) v = Math.round(v);
      if (final) { if (opts.min != null) v = Math.max(opts.min, v); if (opts.max != null) v = Math.min(opts.max, v); el.value = v; }
    }
    const changed = wval(node, name) !== v;
    if (changed) setW(node, name, v);
    if (changed || final) opts.onCommit?.(v, final);
  };
  el.addEventListener("input", () => commit(false));
  el.addEventListener("change", () => commit(true));
  el.addEventListener("blur", () => commit(true));
  return el;
}

function noNativePreview(node) {
  const isPreview = (w) => /^\$\$(canvas-image-preview|comfy_animation_preview)/.test(w?.name || "") || w?.name === "video-preview";
  const strip = () => { if (node.widgets?.some(isPreview)) { node.widgets = node.widgets.filter((w) => !isPreview(w)); node.setDirtyCanvas?.(true, true); } };
  try { Object.defineProperty(node, "imgs", { configurable: true, get: () => undefined, set: () => {} }); } catch {}
  node.onDrawBackground = function () { strip(); };
  const orig = node.onExecuted;
  node.onExecuted = function () { orig?.apply(this, arguments); strip(); };
  return strip;
}

function makePanel(node, name, minH) {
  hideAllWidgets(node);
  const root = h("div.h3is");
  attachCanvasNav(root);
  const dom = node.addDOMWidget(name, name, root, { serialize: false, hideOnZoom: false, hideInPanel: true,
    getValue: () => "", setValue: () => {}, getMinHeight: () => minH });
  dom.serialize = false;
  return root;
}
function brand(title, badge) {
  return h("div.h3is-brand", h("a.h3is-brand-link", { href: SATODIVE_YT_URL, target: "_blank", rel: "noopener" }, h("img", { src: SATODIVE_ICON_URL }), title), badge);
}
async function inputImages() {
  try { const r = await api.fetchApi("/object_info/LoadImage"); const d = await r.json(); return d?.LoadImage?.input?.required?.image?.[0] || []; }
  catch { return []; }
}
function afterConfigure(node, fn) {
  const orig = node.onConfigure;
  node.onConfigure = function (info) { orig?.apply(this, arguments); restoreSavedSize(node, info); fn(info); };
}
function onConn(node, fn) {
  const orig = node.onConnectionsChange;
  node.onConnectionsChange = function () { orig?.apply(this, arguments); setTimeout(() => { fn(); ping(); }, 0); };
}

// =========================================================================== //
// 1. Pictures
// =========================================================================== //
function attachPicturesUI(node) {
  const o = own(node);
  const root = makePanel(node, "h3is_pics", 220);
  const usedBadge = h("span.h3is-badge.mut", "");
  const strip = h("div.h3is-strip.h3is-gbox");
  const addSel = h("select", { title: "Add a picture that is already in ComfyUI/input." });
  const fileInput = h("input", { type: "file", accept: "image/*", multiple: true, style: { display: "none" } });
  const note = h("div.h3is-note", "");
  const getFiles = () => filesOf(node);
  const setFiles = (list) => { setW(node, "picture_files", list.slice(0, 16).join("\n")); render(); };
  // per-picture size (one line per picture, in picture order): auto (official) / match / x2 / max
  const SIZES = [["auto", "Auto", "Official MiniMax H3 Image size (short edge 1024-2048 px). Same as the official workflows."],
    ["match", "Match", "The picture at the same area as the output - more detail from it, more VRAM / time."],
    ["x2", "x2", "Twice the output's area - sharpest detail from this picture, much more VRAM / time."],
    ["max", "Max", "The picture's own full size (every side kept within 128-8192 px)."]];
  const getSizes = (n) => { const rows = String(wval(node, "picture_sizes", "")).split("\n").map((x) => x.trim().toLowerCase());
    return Array.from({ length: n }, (_, i) => (SIZES.some(([v]) => v === rows[i]) ? rows[i] : "auto")); };
  const setSizes = (list) => { const trimmed = [...list]; while (trimmed.length && trimmed[trimmed.length - 1] === "auto") trimmed.pop(); setW(node, "picture_sizes", trimmed.join("\n")); };
  async function upload(files) {
    const names = [];
    for (const file of files) {
      const fd = new FormData(); fd.append("image", file, file.name); fd.append("type", "input"); fd.append("overwrite", "true");
      try { const res = await api.fetchApi("/upload/image", { method: "POST", body: fd }); const d = await res.json(); names.push(d.subfolder ? `${d.subfolder}/${d.name}` : d.name); }
      catch (err) { note.textContent = `Upload failed: ${err}`; }
    }
    if (names.length) { setFiles([...getFiles(), ...names]); fillAdd(); }
  }
  fileInput.onchange = async () => { await upload([...(fileInput.files || [])]); fileInput.value = ""; };
  async function fillAdd() {
    const list = await inputImages();
    clear(addSel); addSel.append(h("option", { value: "" }, "+ Add from input…"));
    for (const f of list) addSel.append(h("option", { value: f }, f));
  }
  addSel.onchange = () => { if (addSel.value) setFiles([...getFiles(), addSel.value]); addSel.value = ""; };
  const drop = h("div.h3is-drop", "Drop pictures here · up to 16 · order = <Picture N>");
  for (const ev of ["dragenter", "dragover"]) drop.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); drop.classList.add("over"); });
  for (const ev of ["dragleave", "drop"]) drop.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); drop.classList.remove("over"); });
  drop.addEventListener("drop", (e) => upload([...(e.dataTransfer?.files || [])].filter((f) => f.type.startsWith("image/"))));

  root.append(brand("Pictures", h("span.h3is-badge", "<Picture N>")),
    h("div.h3is-card.grow", h("div.h3is-sec", h("span", "Pictures"), usedBadge), strip, drop,
      h("div.h3is-row", h("button.h3is-btn.primary", { type: "button", onclick: () => fileInput.click() }, "Upload"), addSel, fileInput), note));

  function roleOf(i, mode) {
    if (mode === "Character swap") return i === 1 ? "scene" : i === 2 ? "character" : "reference";
    if (mode === "Edit (pictures)") return i === 1 ? "to edit" : "reference";
    return "reference";
  }
  let lastKey = "";
  function render(force = false) {
    const files = getFiles(), socks = socketSlots(node);
    const ps = findDown(node, CLS.prompt);
    const mode = ps ? wval(ps, "mode", MODES[0][0]) : null;
    const n = Math.max(files.length, ...Object.keys(socks).map(Number), 0);
    const slots = [];
    for (let i = 1; i <= n; i++) { if (socks[i]) slots.push({ sock: i }); else if (i <= files.length) slots.push({ file: files[i - 1], fi: i - 1 }); }
    let used = slots.length;
    if (ps) {
      const ch = wval(ps, "pictures", "by mode + prompt");
      used = ch === "none" ? 0 : ch === "all connected" ? slots.length : Math.min(slots.length, Math.max(MODE_MIN[mode] ?? 0, namedPictures(wval(ps, "prompt", ""))));
    }
    const sizes = getSizes(slots.length);
    const slotOf = (fi) => slots.findIndex((x) => x.fi === fi);
    const key = JSON.stringify([files, socks, mode, used, sizes]);
    if (!force && key === lastKey) return;              // repaint only when something really changed (keeps clicks)
    lastKey = key;
    clear(strip);
    slots.forEach((s, k) => {
      const i = k + 1, th = h("div.th");
      if (s.file) {
        const img = h("img", { src: viewURL(s.file), alt: s.file, title: s.file });
        img.onload = () => { DIMS[s.file] = [img.naturalWidth, img.naturalHeight]; if (i === 1) ping(); };
        th.append(img);
      } else th.append(h("div.sock", `image_${s.sock} socket`));
      const swapWith = (other) => {                      // move the picture and its size together
        const f = getFiles(), z = getSizes(slots.length), a = slotOf(s.fi), b = slotOf(other);
        [f[other], f[s.fi]] = [f[s.fi], f[other]];
        if (a >= 0 && b >= 0) [z[a], z[b]] = [z[b], z[a]];
        setSizes(z); setFiles(f);
      };
      const tools = s.file ? h("div.tools",
        h("button", { type: "button", title: "Move left", onclick: () => { if (s.fi > 0) swapWith(s.fi - 1); } }, "◀"),
        h("button", { type: "button", title: "Move right", onclick: () => { if (s.fi < getFiles().length - 1) swapWith(s.fi + 1); } }, "▶"),
        h("button", { type: "button", title: "Remove", onclick: () => { const f = getFiles(), z = getSizes(slots.length); f.splice(s.fi, 1); z.splice(k, 1); setSizes(z); setFiles(f); } }, "✕")) : null;
      const sizeSel = h("select.h3is-size", { title: SIZES.find(([v]) => v === sizes[k])[2] });
      for (const [v, l] of SIZES) sizeSel.append(h("option", { value: v }, l));
      sizeSel.value = sizes[k];
      sizeSel.onchange = () => { const z = getSizes(slots.length); z[k] = sizeSel.value; setSizes(z); sizeSel.title = SIZES.find(([v]) => v === sizeSel.value)[2]; render(true); };
      strip.append(h("div.h3is-tile" + (k < used ? ".used" : ".unused"), th, h("div.cap", h("b", `<Picture ${i}>`), h("span", mode ? roleOf(i, mode) : s.file || "socket")),
        h("div.h3is-sizerow", h("span", "Size"), sizeSel), tools));
    });
    if (!slots.length) strip.append(h("div.h3is-note", { style: { gridColumn: "1 / -1" } }, "No picture yet. Text → Image needs none; Edit needs 1; Character Swap needs 2."));
    usedBadge.textContent = ps ? `${used} used / ${slots.length}` : `${slots.length} loaded`;
    const need = mode ? MODE_MIN[mode] ?? 0 : 0;
    usedBadge.className = "h3is-badge" + (slots.length < need ? " amber" : used ? " green" : " mut");
    note.textContent = slots.length < need ? `${mode} needs ${need} picture${need > 1 ? "s" : ""} - add ${need - slots.length} more.` :
      ps ? "Dimmed pictures stay loaded but are not sent in this mode." : "Connect 'pictures' to the H3 Image Prompt Studio.";
  }
  o.on(window, PING, () => render());
  onConn(node, () => render(true));
  afterConfigure(node, () => render(true));
  applyInitialSize(node, 380, 560);
  fillAdd();
  render(true);
}

// =========================================================================== //
// 2. Prompt Studio
// =========================================================================== //
function attachPromptUI(node) {
  const o = own(node);
  const root = makePanel(node, "h3is_prompt", 320);
  const W = (n, d) => wval(node, n, d);
  const modeBadge = h("span.h3is-badge", "");
  const modeNote = h("div.h3is-note", "");
  const modeSeg = makeSeg(W("mode", MODES[0][0]), MODES, (v) => { setW(node, "mode", v); refresh(); });
  modeSeg.classList.add("h3is-modeseg");

  const wordBadge = h("span.h3is-badge.mut", "0 words");
  const promptTa = h("textarea.h3is-gbox", { rows: 7, placeholder: "Describe the image, or the change. Prose works best: what it is, the subject, pose, setting, light, camera. Name pictures as <Picture 1>, <Picture 2>…" });
  promptTa.value = W("prompt", "");
  let typing = null;
  promptTa.oninput = () => { setWidget(node, "prompt", promptTa.value); syncVersion(); words(); track(); clearTimeout(typing); typing = setTimeout(ping, 250); };
  // ---- your original prompt is never lost: Original / Enhanced switch + history (saved in the workflow)
  const versionsOf = () => node.properties?._h3is_versions || null;
  function syncVersion() {                          // edits go to the version you are looking at
    const v = versionsOf();
    if (v && v[v.active] !== promptTa.value) { v[v.active] = promptTa.value; }
  }
  const verSeg = makeSeg("enhanced", [["original", "Original (yours)", "Your prompt before the enhancer - your edits to it are kept."], ["enhanced", "Enhanced", "The LLM's version - your edits to it are kept."]],
    (k) => { const v = versionsOf(); if (!v) return; syncVersion(); v.active = k; promptTa.value = v[k] || ""; setW(node, "prompt", promptTa.value); words(); renderHistory(); });
  const histList = h("div", { style: { display: "flex", flexDirection: "column", gap: "4px", marginTop: "6px", maxHeight: "220px", overflowY: "auto" } });
  const histBox = h("details", h("summary", "Prompt history"), histList);
  const verRow = h("div.h3is-prop", { title: "Switch between your original prompt and the enhanced one at any time." }, h("span.h3is-lbl", "Version"), verSeg);
  function usePrompt(text, label) {
    const v = versionsOf(); if (v) { syncVersion(); v.active = label; v[label] = text; }
    promptTa.value = text; setW(node, "prompt", text); words(); renderHistory();
  }
  function renderHistory() {
    const v = versionsOf(), hist = node.properties?._h3is_history || [];
    verRow.style.display = v ? "grid" : "none";
    if (v) verSeg.setVal(v.active);
    histBox.style.display = hist.length ? "" : "none";
    clear(histList);
    hist.forEach((e, i) => {
      const when = new Date(e.t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      histList.append(h("div", { style: { background: "var(--inset)", border: "1px solid var(--line)", borderRadius: "5px", padding: "5px 7px", display: "flex", flexDirection: "column", gap: "4px" } },
        h("div.h3is-note", { title: e.original }, `${when} · yours: ${e.original.slice(0, 90)}${e.original.length > 90 ? "…" : ""}`),
        h("div.h3is-row",
          h("button.h3is-btn.sm", { type: "button", title: e.original, onclick: () => { node.properties._h3is_versions = { original: e.original, enhanced: e.enhanced, active: "original" }; usePrompt(e.original, "original"); } }, "Use original"),
          h("button.h3is-btn.sm", { type: "button", title: e.enhanced, onclick: () => { node.properties._h3is_versions = { original: e.original, enhanced: e.enhanced, active: "enhanced" }; usePrompt(e.enhanced, "enhanced"); } }, "Use enhanced"),
          i === 0 ? null : h("button.h3is-btn.sm.danger", { type: "button", title: "Remove from history", onclick: () => { hist.splice(i, 1); notifyGraphChanged(node); track(); renderHistory(); } }, "✕"))));
    });
  }
  function rememberPair(original, enhanced) {
    node.properties = node.properties || {};
    node.properties._h3is_versions = { original, enhanced, active: "enhanced" };
    const hist = node.properties._h3is_history = node.properties._h3is_history || [];
    hist.unshift({ original, enhanced, t: Date.now() });
    hist.splice(15);                                 // keep the last 15 pairs
    notifyGraphChanged(node); track();
  }
  const taHeight = persistTextareaHeight(node, promptTa, "prompt");
  o.add(() => taHeight.disconnect?.());
  const chips = h("div.h3is-chips");
  const insertAtCursor = (t) => {
    const s = promptTa.selectionStart ?? promptTa.value.length, e = promptTa.selectionEnd ?? s;
    promptTa.value = promptTa.value.slice(0, s) + t + promptTa.value.slice(e);
    promptTa.focus(); promptTa.selectionStart = promptTa.selectionEnd = s + t.length;
    setW(node, "prompt", promptTa.value); words();
  };
  const addSentence = (s) => {
    const cur = promptTa.value.trim();
    if (cur.includes(s)) return;
    promptTa.value = cur ? `${cur}${/[.!?]$/.test(cur) ? "" : "."} ${s}` : s;
    setW(node, "prompt", promptTa.value); words();
  };
  const FIXES = [
    ["No text", "The image contains no text, letters or numbers.", "Stops stray lettering (official MiniMax wording)."],
    ["Neutral colour", "Neutral white balance.", "Fixes a colour cast."],
    ["Exact count", "Exactly one person, no other people.", "Stops extra people - edit the number."],
    ["Match light", "The light direction and shadows match the scene.", "Fixes a pasted-in look on added things."],
    ["Keep the rest", "Everything else in <Picture 1> stays exactly the same.", "Edit: keeps what you did not ask to change."],
    ["Don't carry over", "Do not carry over the backdrop or pose of the reference pictures.", "Stops a character sheet's background / pose leaking in."],
  ];
  const fixRow = h("div.h3is-chips", h("span.h3is-lbl", { style: { alignSelf: "center" } }, "Fixes:"),
    ...FIXES.map(([l, s, t]) => h("button.h3is-chip", { type: "button", title: `${t}\nAdds: "${s}"`, onclick: () => addSentence(s) }, "+ " + l)));
  const STARTERS = {
    edit: ["Edit starter", "Edit prompt layout that works best: what stays, then the change as a result, then 'everything else stays'.",
      "Edit <Picture 1>: keep the people, their faces, poses and clothing, the camera angle and the lighting. Change: <describe the finished result>. Everything else in <Picture 1> stays exactly the same."],
    swap: ["Swap starter", "The swap LoRA author's instruction format - replace <who> with how you would point at the person (clothing, position, action).",
      "Replace the <who: e.g. woman in the dark jacket on the left> in <Picture 1> with the character from <Picture 2>. Keep her position, pose, and expression. Preserve the background and everyone else in the scene. Carry over the reference character's costume and materials, and match the light in the source shot."],
  };
  const starterKind = () => (W("mode") === "Character swap" ? "swap" : "edit");
  const editStarter = h("button.h3is-btn.sm", { type: "button",
    onclick: () => { const [label, , text] = STARTERS[starterKind()];
      if (promptTa.value.trim() && !confirm(`Replace your prompt with the ${label.toLowerCase()}?`)) return;
      promptTa.value = text; setW(node, "prompt", promptTa.value); words(); } }, "Edit starter");
  const syncStarter = () => { const [label, tip] = STARTERS[starterKind()]; editStarter.textContent = label; editStarter.title = tip; };

  // ✨ Enhance: only the LLM runs as its own small job; the answer is reviewed before it replaces the prompt
  const enhStatus = h("span.h3is-note", "");
  const enhNote = h("div.h3is-note", "");
  const reviewBox = h("div.h3is-review", { style: { display: "none" } });
  const enhBtn = h("button.h3is-btn.green", { type: "button", title: "Rewrite your idea into a MiniMax H3 Image prompt with the separate Prompt Writer LLM (official MiniMax enhancer prompt). Only the LLM runs - you review the result before it is used." }, "✨ Enhance prompt");
  let enhJob = null;
  function upstream(output, id, keep) {
    if (keep[id] || !output[id]) return;
    keep[id] = output[id];
    for (const v of Object.values(output[id].inputs || {})) if (Array.isArray(v) && v.length === 2 && typeof v[1] === "number") upstream(output, String(v[0]), keep);
  }
  // the job never gets stuck: it ends on the result, an error, a stop, a cached (no 'executed') run, or Cancel
  const ENH_LABEL = "✨ Enhance prompt";
  let enhT0 = 0, enhTick = null, enhTok = "";
  function startClock() {
    enhT0 = Date.now(); enhTok = ""; clearInterval(enhTick);
    enhTick = setInterval(() => { if (enhJob) enhStatus.textContent = `Enhancing… ${Math.round((Date.now() - enhT0) / 1000)} s${enhTok} (LLM only, no image)`; }, 1000);
  }
  o.add(() => clearInterval(enhTick));
  o.on(api, "progress", (e) => {
    const d = e.detail || {};
    if (!enhJob || (d.prompt_id && d.prompt_id !== enhJob) || String(d.node) !== "h3is_writer") return;
    const rate = (d.value || 0) / Math.max(1, (Date.now() - enhT0) / 1000);
    enhTok = ` · ${d.value}/${d.max} tokens · ${rate.toFixed(1)} tok/s`;
  });
  function endJob(msg) {
    clearInterval(enhTick);
    enhJob = null; enhBtn.disabled = false; enhBtn.textContent = ENH_LABEL; enhBtn.classList.add("green"); enhBtn.classList.remove("danger");
    if (msg != null) enhStatus.textContent = msg;
  }
  async function resultFromHistory(id) {           // a cached writer sends no 'executed' - its answer is in the history
    try {
      const res = await api.fetchApi(`/history/${encodeURIComponent(id)}`);
      const hist = (await res.json())?.[id];
      return hist?.outputs?.h3is_writer?.h3img_writer?.[0] || null;
    } catch { return null; }
  }
  async function cancelJob() {
    const id = enhJob;
    endJob("Enhance cancelled.");
    try { await api.fetchApi("/queue", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ delete: [id] }) }); } catch {}
    try { await api.fetchApi("/interrupt", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt_id: id }) }); } catch {}
  }
  enhBtn.onclick = async () => {
    if (enhJob) { cancelJob(); return; }
    if (!promptTa.value.trim()) { enhStatus.textContent = "Write your idea first."; return; }
    enhBtn.disabled = true; enhStatus.textContent = "Enhancing… (LLM only, no image)";
    try {
      const { output } = await app.graphToPrompt();
      const me = output[String(node.id)];
      const pics = picsOfPrompt(node);
      const job = {};
      const inputs = { mode: W("mode"), prompt: promptTa.value, picture_files: pics ? wval(pics, "picture_files", "") : "", pictures: W("pictures"),
        enhancer_llm: W("enhancer_llm", "None"), pe_max_tokens: W("pe_max_tokens", 2048), pe_temperature: W("pe_temperature", 1),
        pe_top_k: W("pe_top_k", 20), pe_top_p: W("pe_top_p", 0.95), pe_thinking: W("pe_thinking", false), pe_seed: W("pe_seed", 0),
        custom_enhancer_prompt: W("custom_enhancer_prompt", ""), writer_style: W("writer_style", "Detailed sections"),
        free_vram_for_llm: W("free_vram_for_llm", true), nonce: Date.now() };
      const link = me?.inputs?.enhancer_clip;
      if (Array.isArray(link)) { upstream(output, String(link[0]), job); inputs.clip = link; }
      job["h3is_writer"] = { class_type: "H3ImagePromptWriter_SatoDive", inputs, _meta: { title: "H3 Image Prompt Writer (Enhance)" } };
      const res = await api.fetchApi("/prompt", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt: job, client_id: api.clientId }) });
      const data = await res.json();
      if (!res.ok || data.error) throw new Error(data?.error?.message || JSON.stringify(data?.node_errors || data).slice(0, 300));
      enhJob = data.prompt_id; startClock();
      enhBtn.disabled = false; enhBtn.textContent = "✕ Cancel enhance"; enhBtn.classList.remove("green"); enhBtn.classList.add("danger");
    } catch (err) { endJob(`Enhance failed: ${err.message || err}`); }
  };
  function showReview(r) {
    endJob();
    if (!r.ok) { enhStatus.textContent = "The LLM gave nothing usable."; reportNote.textContent = r.report || ""; return; }
    enhStatus.textContent = "";
    const afterTa = h("textarea", { rows: 8 }); afterTa.value = r.after;
    const offSw = makeSwitch(true, () => {}, "Turn 'Enhance at every render' off", "ON (default): the applied prompt is final, so the LLM does not rewrite it again at render. OFF: leave that switch as it is.");
    clear(reviewBox);
    reviewBox.append(
      h("div.h3is-sec", h("span", "Review the enhanced prompt"), r.aspect_ratio ? h("span.h3is-badge", `ratio ${r.aspect_ratio}`) : h("span")),
      h("details", h("summary", "Your original"), h("div.h3is-note", { style: { whiteSpace: "pre-wrap" } }, r.before)),
      afterTa, offSw,
      h("div.h3is-row",
        h("button.h3is-btn.primary", { type: "button", onclick: () => {
          rememberPair(r.before, afterTa.value);
          promptTa.value = afterTa.value; setWidget(node, "prompt", afterTa.value); renderHistory();
          if (offSw.classList.contains("on")) { setWidget(node, "prompt_enhancer", false); peSw.setVal(false); }
          const s = findDown(node, CLS.sampler);
          if (s && r.aspect_ratio && W("mode") === "Text to image" && wval(s, "aspect_ratio") === "auto" && RATIOS[r.aspect_ratio]) setWidget(s, "aspect_ratio", r.aspect_ratio);
          reviewBox.style.display = "none"; words(); ping();
        } }, "Apply"),
        h("button.h3is-btn", { type: "button", onclick: () => { reviewBox.style.display = "none"; } }, "Discard")));
    reviewBox.style.display = "flex";
  }
  const mine = (d) => enhJob && d && d.prompt_id === enhJob;
  o.on(api, "executed", (e) => { const d = e.detail || {}; if (mine(d) && d.output?.h3img_writer?.[0]) showReview(d.output.h3img_writer[0]); });
  o.on(api, "execution_error", (e) => { const d = e.detail || {}; if (mine(d)) endJob(`Enhance failed: ${d.exception_message || "error"}`); });
  o.on(api, "execution_interrupted", (e) => { const d = e.detail || {}; if (mine(d) || (enhJob && !d.prompt_id)) endJob("Enhance stopped."); });
  o.on(api, "status", async (e) => {                // queue empty but our job never finished (cleared / stopped while waiting)
    if (!enhJob || e.detail?.exec_info?.queue_remaining !== 0) return;
    const id = enhJob;
    await new Promise((r) => setTimeout(r, 400));     // let a late 'executed' / 'execution_success' arrive first
    if (enhJob !== id) return;
    const r = await resultFromHistory(id);
    if (enhJob !== id) return;
    if (r) showReview(r); else endJob("Enhance did not finish (stopped or removed from the queue) - press it again.");
  });
  o.on(api, "execution_success", async (e) => {
    const d = e.detail || {};
    if (!mine(d)) return;
    const id = enhJob, r = await resultFromHistory(id);
    if (enhJob !== id) return;                       // already ended by 'executed'
    if (r) showReview(r); else endJob("The LLM finished but returned nothing - see the console.");
  });

  const peSw = makeSwitch(!!W("prompt_enhancer", false), (v) => { setW(node, "prompt_enhancer", v); refresh(); }, "Enhance at every render",
    "ON: at every Run the LLM rewrites your prompt first (like the official workflows), unreviewed. OFF (default): your prompt is used as written; use ✨ Enhance prompt to rewrite it once and review it.");
  const llmSel = h("select");
  for (const v of getWidget(node, "enhancer_llm")?.options?.values || ["None"]) llmSel.append(h("option", { value: v }, v));
  llmSel.value = W("enhancer_llm", "None");
  llmSel.onchange = () => { setW(node, "enhancer_llm", llmSel.value); refresh(); };
  const llmRow = h("div.h3is-prop", h("span.h3is-lbl", "Enhancer LLM"), llmSel);
  const useSeg = makeSeg(W("pictures", "by mode + prompt"), [
    ["by mode + prompt", "By mode + prompt", "Text → Image: none · Edit: picture 1 · Swap: pictures 1 + 2 - plus every picture the prompt names."],
    ["all connected", "All", "Every picture goes to the model."], ["none", "None", "No picture goes to the model."]],
  (v) => setW(node, "pictures", v));

  const num = (name, attrs, int = true) => liveField(h("input", { type: "number", value: W(name, attrs.value), ...attrs }), node, name, { min: attrs.min, max: attrs.max, int });
  const peTok = num("pe_max_tokens", { min: 256, max: 32768, step: 256, value: 2048 });
  const peTemp = num("pe_temperature", { min: 0.01, max: 2, step: 0.05, value: 1 }, false);
  const peK = num("pe_top_k", { min: 0, max: 1000, value: 20 });
  const peP = num("pe_top_p", { min: 0, max: 1, step: 0.01, value: 0.95 }, false);
  const peSeed = num("pe_seed", { min: 0, value: 0 });
  const peThink = makeSwitch(!!W("pe_thinking", false), (v) => { setW(node, "pe_thinking", v); speedSeg?.setVal(v ? "thorough" : "fast"); }, "Thinking", "ON (official): the LLM reasons first, then answers. OFF: faster, a bit weaker.");
  const peCustom = h("textarea", { rows: 3, placeholder: "Empty = the official MiniMax enhancer prompt of the mode. Your text replaces it; {input text} = your prompt." });
  peCustom.value = W("custom_enhancer_prompt", "");
  liveField(peCustom, node, "custom_enhancer_prompt", { text: true });
  const reportNote = h("div.h3is-note", { style: { whiteSpace: "pre-wrap", fontFamily: "ui-monospace, Consolas, monospace", fontSize: "11px" } }, "");
  const styleSeg = makeSeg(W("writer_style", "Detailed sections"), [
    ["Detailed sections", "Detailed sections", "Text → Image: a long art-directed prompt - opening paragraph + labelled sections ([Setting], [Foreground Subject], [Lens and Composition], [Color and Image Quality]...), in the language of the medium you asked for (photo, anime, watercolor, 3D, poster). MiniMax-H3-Image follows long detailed prompts best."],
    ["Official MiniMax", "Official MiniMax", "The official MiniMax H3 Image enhancer prompt (one dense paragraph)."]],
  (v) => { setW(node, "writer_style", v); styleNote(); });
  const styleHint = h("div.h3is-note", "");
  const speedOf = () => (W("pe_thinking", false) ? "thorough" : "fast");
  const speedSeg = makeSeg(speedOf(), [
    ["fast", "Fast", "Thinking off, up to 2048 tokens: the LLM writes the prompt straight away (about 30 s - 1 min with a 4B-9B model)."],
    ["thorough", "Thorough (official)", "Thinking on, up to 8192 tokens: the LLM reasons first - often 5-10 minutes on a 12 GB GPU."]],
  (v) => { const th = v === "thorough"; setWidget(node, "pe_thinking", th); setWidget(node, "pe_max_tokens", th ? 8192 : 2048);
    peThink.setVal(th); peTok.value = th ? 8192 : 2048; ping(); track(); });
  const styleNote = () => {
    const m = W("mode");
    styleHint.textContent = m === "Text to image" ? ""
      : m === "Character swap" ? "Swap: ✨ Enhance writes the swap LoRA's short instruction (who to replace, keep pose / background, carry over the costume) - no long description."
      : "Edit: ✨ Enhance uses the official MiniMax edit prompt (it describes the changes to your picture).";
    syncStarter?.();
  };

  root.append(
    brand("Prompt Studio", modeBadge),
    h("div.h3is-card", h("div.h3is-sec", h("span", "Mode"), h("span.h3is-badge.mut", "drives the whole workflow")), modeSeg, modeNote),
    h("div.h3is-card.grow", h("div.h3is-sec", h("span", "Prompt"), wordBadge), chips, promptTa, fixRow,
      h("div.h3is-row", enhBtn, editStarter, enhStatus), enhNote, reviewBox, verRow, histBox,
      h("div.h3is-prop", { title: "Which pictures reach the model." }, h("span.h3is-lbl", "Send pictures"), useSeg)),
    h("div.h3is-card", h("div.h3is-sec", h("span", "Prompt Writer LLM"), h("span.h3is-badge.green", "official PE prompts")),
      h("div.h3is-prop", { title: "How the LLM writes your prompt (Text → Image)." }, h("span.h3is-lbl", "Writer style"), styleSeg), styleHint,
      h("div.h3is-prop", { title: "Fast = no thinking (default). Thorough = the official thinking mode, much slower." }, h("span.h3is-lbl", "Speed"), speedSeg),
      h("div.h3is-row", { style: { justifyContent: "space-between" } }, peSw), llmRow,
      h("details", h("summary", "LLM settings"), h("div", { style: { display: "flex", flexDirection: "column", gap: "6px", marginTop: "6px" } },
        h("div.h3is-grid3", h("div", h("div.h3is-lbl", "Max Tokens"), peTok), h("div", h("div.h3is-lbl", "Temperature"), peTemp), h("div", h("div.h3is-lbl", "Top K"), peK)),
        h("div.h3is-grid3", h("div", h("div.h3is-lbl", "Top P"), peP), h("div", h("div.h3is-lbl", "LLM Seed"), peSeed), h("div", h("div.h3is-lbl", " "), peThink)),
        peCustom, h("div.h3is-note", "Same prompt + pictures + LLM seed = cached answer.")))),
    h("details", h("summary", "Last run report"), reportNote));

  function words() { wordBadge.textContent = `${(promptTa.value.trim().match(/\S+/g) || []).length} words`; }
  let lastChips = -1;
  function refresh() {
    if (promptTa.value !== W("prompt", "")) promptTa.value = W("prompt", "");
    styleNote?.();
    syncVersion();
    const mode = W("mode", MODES[0][0]);
    modeSeg.setVal(mode);
    const m = MODES.find((x) => x[0] === mode) || MODES[0];
    modeBadge.textContent = m[1]; modeNote.textContent = m[2];
    words();
    const sock = (node.inputs || []).some((i) => i.name === "enhancer_clip" && i.link != null);
    llmRow.style.display = sock ? "none" : "grid";
    enhNote.textContent = sock ? "LLM: the Prompt Writer LLM node (separate text encoder)." : (W("enhancer_llm", "None") === "None" ? "No LLM: connect the Prompt Writer LLM (Load CLIP) to 'enhancer_clip' or pick one below." : `LLM: ${W("enhancer_llm")}`);
    const pics = picsOfPrompt(node);
    const n = Math.max(1, filesOf(pics).length + Object.keys(socketSlots(pics)).length);
    if (n !== lastChips) { lastChips = n; clear(chips); for (let k = 1; k <= n; k++) chips.append(h("button.h3is-chip", { type: "button", title: "Insert at the cursor", onclick: () => insertAtCursor(`<Picture ${k}>`) }, `<Picture ${k}>`)); }
  }
  o.on(window, PING, refresh);
  onConn(node, refresh);
  afterConfigure(node, () => {
    promptTa.value = W("prompt", ""); taHeight.restore(); renderHistory();
    peSw.setVal(!!W("prompt_enhancer", false)); llmSel.value = W("enhancer_llm", "None"); useSeg.setVal(W("pictures", "by mode + prompt"));
    peTok.value = W("pe_max_tokens", 2048); peTemp.value = W("pe_temperature", 1); peK.value = W("pe_top_k", 20); peP.value = W("pe_top_p", 0.95);
    peSeed.value = W("pe_seed", 0); peThink.setVal(!!W("pe_thinking", false)); peCustom.value = W("custom_enhancer_prompt", "");
    styleSeg.setVal(W("writer_style", "Detailed sections"));
    speedSeg.setVal(speedOf());
    if (node.properties?._h3is_report) reportNote.textContent = node.properties._h3is_report;
    lastChips = -1; refresh();
  });
  const origExec = node.onExecuted;
  node.onExecuted = function (out) {
    origExec?.apply(this, arguments);
    const r = out?.h3img_prompt?.[0]; if (!r) return;
    node.properties = node.properties || {}; node.properties._h3is_report = r.report; reportNote.textContent = r.report || "";
  };
  applyInitialSize(node, 500, 900);
  renderHistory();
  refresh();
}

// =========================================================================== //
// 3. Sampler
// =========================================================================== //
function attachSamplerUI(node) {
  const o = own(node);
  const root = makePanel(node, "h3is_sampler", 300);
  const W = (n, d) => wval(node, n, d);
  const resBadge = h("span.h3is-badge", "");
  const aspSel = h("select", { title: "auto: Edit / Swap = picture 1's shape; Text → Image = the enhancer's ratio (1:1 without it). custom = exact width × height." });
  for (const v of getWidget(node, "aspect_ratio")?.options?.values || ["auto"]) aspSel.append(h("option", { value: v }, v));
  aspSel.value = W("aspect_ratio", "auto");
  aspSel.onchange = () => { setW(node, "aspect_ratio", aspSel.value); refreshRes(); };
  const mpIn = h("input", { type: "number", min: 0.25, max: 100, step: 0.25, value: W("megapixels", 16), title: "0.25-100 MP. Native ~16 MP; 4-20 MP tested; above 20 MP experimental. 4 MP is much faster on 12 GB." });
  const mpSeg = makeSeg(null, [[1, "1 MP", "Fast / what the swap LoRA was tested at."], [4, "4 MP", "Drafts; good on 12 GB GPUs."], [16, "16 MP", "Native quality (official default)."], [24, "24 MP", "Experimental, more VRAM."]],
    (v) => { mpIn.value = v; setW(node, "megapixels", v); refreshRes(); });
  liveField(mpIn, node, "megapixels", { min: 0.25, max: 100, onCommit: () => refreshRes() });
  const wIn = h("input", { type: "number", min: 64, max: 16384, step: 32, value: W("width", 2048) });
  const hIn = h("input", { type: "number", min: 64, max: 16384, step: 32, value: W("height", 2048) });
  liveField(wIn, node, "width", { min: 64, max: 16384, int: true, onCommit: () => refreshRes() });
  liveField(hIn, node, "height", { min: 64, max: 16384, int: true, onCommit: () => refreshRes() });
  const customRow = h("div.h3is-grid2", h("div", h("div.h3is-lbl", "Width"), wIn), h("div", h("div.h3is-lbl", "Height"), hIn));
  const mpRow = h("div", { style: { display: "flex", flexDirection: "column", gap: "6px" } },
    h("div.h3is-prop", h("span.h3is-lbl", "Megapixels"), mpIn), mpSeg);
  const resNote = h("div.h3is-note", "");

  const stepsIn = h("input", { type: "number", min: 1, max: 100, value: W("steps", 6) });
  const cfgIn = h("input", { type: "number", min: 0, max: 20, step: 0.1, value: W("cfg", 1) });
  const mkSel = (name) => { const s = h("select"); for (const v of getWidget(node, name)?.options?.values || []) s.append(h("option", { value: v }, v)); s.value = W(name, ""); return s; };
  const sampSel = mkSel("sampler_name"), schedSel = mkSel("scheduler");
  const presetOf = () => { const s = +stepsIn.value, c = +cfgIn.value, sm = sampSel.value, sc = schedSel.value;
    if (c !== 1 || sc !== "simple") return null; if (sm === "euler" && s === 6) return "official"; if (sm === "lcm" && s === 6) return "skin"; if (sm === "lcm" && s === 4) return "fast"; return null; };
  const presetSeg = makeSeg(null, [
    ["official", "Official · euler 6", "6 steps, CFG 1, euler + simple - the distilled checkpoint's settings."],
    ["skin", "Skin · lcm 6", "Community finding: lcm at 6 steps gives the most realistic skin."],
    ["fast", "Fast · lcm 4", "Community finding: lcm at 4 steps still works - quicker drafts."]],
  (v) => { const steps = v === "fast" ? 4 : 6, samp = v === "official" ? "euler" : "lcm";
    stepsIn.value = steps; cfgIn.value = 1; sampSel.value = samp; schedSel.value = "simple";
    setWidget(node, "steps", steps); setWidget(node, "cfg", 1); setWidget(node, "sampler_name", samp); setWidget(node, "scheduler", "simple"); ping(); track(); });
  liveField(stepsIn, node, "steps", { min: 1, max: 100, int: true, onCommit: () => presetSeg.setVal(presetOf()) });
  liveField(cfgIn, node, "cfg", { min: 0, max: 20, onCommit: () => presetSeg.setVal(presetOf()) });
  sampSel.onchange = () => { setW(node, "sampler_name", sampSel.value); presetSeg.setVal(presetOf()); };
  schedSel.onchange = () => { setW(node, "scheduler", schedSel.value); presetSeg.setVal(presetOf()); };
  const wSeed = getWidget(node, "seed"), wCtrl = getWidget(node, "control_after_generate");
  const seedIn = h("input", { type: "number", value: wSeed?.value ?? 0, title: "Image seed. Typing a seed pins it to Fixed." });
  const ctrlSeg = makeSeg(wCtrl?.value === "fixed" ? "fixed" : "randomize", [["randomize", "Random", "A new seed on every Run."], ["fixed", "Fixed", "Keep this seed."]],
    (v) => { if (wCtrl) { wCtrl.value = v; wCtrl.callback?.(v); notifyGraphChanged(node); track(); } });
  ctrlSeg.style.width = "128px"; ctrlSeg.style.flex = "none";
  liveField(seedIn, node, "seed", { min: 0, int: true, onCommit: (v, final) => { if (wCtrl && wCtrl.value !== "fixed") { wCtrl.value = "fixed"; ctrlSeg.setVal("fixed"); track(); } } });
  if (wCtrl) { const a = wCtrl.afterQueued; wCtrl.afterQueued = function () { a?.apply(this, arguments); if (wSeed) seedIn.value = wSeed.value; }; }
  const rnd = h("button.h3is-btn.sm", { type: "button", title: "New random seed now", onclick: () => { const s = Math.floor(Math.random() * 900719925474099); seedIn.value = s; setW(node, "seed", s); } }, "🎲");
  const lastBadge = h("span.h3is-badge.mut", "not run yet");
  const finalBtn = h("button.h3is-btn.sm", { type: "button", title: "Community workflow: try ideas at 4 MP, then render the keeper at 16 MP with the same seed. Sets 16 MP and pins the last render's seed.",
    onclick: () => { const r = node.properties?._h3is_render; mpIn.value = 16; setW(node, "megapixels", 16);
      if (r) { seedIn.value = r.seed; setW(node, "seed", r.seed); if (wCtrl) { wCtrl.value = "fixed"; ctrlSeg.setVal("fixed"); } }
      refreshRes(); } }, "Final at 16 MP · same seed");

  // Preview: live sampling frames, then the final image - it stays (also across tab switches), sized by the node
  const pvStage = h("div.h3is-preview.h3is-stage.h3is-gbox");
  const pvBar = h("div.h3is-progress", h("i"));
  const previewCard = h("div.h3is-card.grow", h("div.h3is-sec", h("span", "Preview"), h("span.h3is-badge.mut", "live → final")), pvBar, pvStage,
    h("div.h3is-note", "Swap mode renders with 'swap_model' (the swap LoRA). Full result, compare and save: H3 Image Output."));
  let pvURL = null;
  function showPreview(src) {
    clear(pvStage);
    const keep = node.properties?._h3is_preview;
    const url = src || (keep ? viewURL(keep.filename, keep.type || "output", keep.subfolder || "") : null);
    if (!url) { pvStage.append(h("div.h3is-preview-empty", "The live preview and the last image show here.")); return; }
    const img = h("img", { src: url, title: keep && !src ? "Last render - click to open full size" : "Live sampling preview" });
    if (!src) img.onclick = () => window.open(url, "_blank");
    pvStage.append(img);
  }
  o.on(api, "b_preview_with_metadata", (e) => {
    const d = e.detail || {}, id = String(node.id);
    if (String(d.nodeId) !== id && String(d.displayNodeId) !== id) return;
    if (pvURL) URL.revokeObjectURL(pvURL);
    pvURL = URL.createObjectURL(d.blob); showPreview(pvURL);
  });
  o.on(api, "progress", (e) => { const d = e.detail || {}; if (String(d.node) === String(node.id)) pvBar.firstChild.style.width = `${Math.round((100 * (d.value || 0)) / Math.max(1, d.max || 1))}%`; });
  o.on(api, "executed", (e) => {                    // the final image comes from the linked Output node
    const d = e.detail || {}, outNode = findDown(node, CLS.output);
    if (!outNode || String(d.node) !== String(outNode.id)) return;
    const r = d.output?.h3img_result?.[0];
    if (!r?.image) return;
    node.properties = node.properties || {}; node.properties._h3is_preview = r.image;
    if (pvURL) { URL.revokeObjectURL(pvURL); pvURL = null; }
    pvBar.firstChild.style.width = "100%";
    showPreview(); notifyGraphChanged(node);
  });
  o.add(() => { if (pvURL) URL.revokeObjectURL(pvURL); });

  root.append(
    brand("Sampler", lastBadge),
    h("div.h3is-card", h("div.h3is-sec", h("span", "Resolution"), resBadge), h("div.h3is-prop", h("span.h3is-lbl", "Aspect Ratio"), aspSel), mpRow, customRow, resNote, h("div.h3is-row", finalBtn)),
    h("div.h3is-card", h("div.h3is-sec", h("span", "Sampler"), h("span.h3is-badge.mut", "CFG 1 · no negative")), presetSeg,
      h("div.h3is-grid2", h("div", h("div.h3is-lbl", "Steps"), stepsIn), h("div", h("div.h3is-lbl", "CFG"), cfgIn)),
      h("div.h3is-grid2", h("div", h("div.h3is-lbl", "Sampler"), sampSel), h("div", h("div.h3is-lbl", "Scheduler"), schedSel)),
      h("div.h3is-prop", h("span.h3is-lbl", "Seed"), h("div.h3is-row", seedIn, rnd, ctrlSeg))),
    previewCard);

  function refreshRes() {
    const ps = promptOfSampler(node), mode = ps ? wval(ps, "mode", MODES[0][0]) : "Text to image";
    const lockShape = mode !== "Text to image";          // Edit / Swap always keep picture 1's shape
    aspSel.disabled = lockShape; wIn.disabled = lockShape; hIn.disabled = lockShape;
    aspSel.title = lockShape ? `${mode} keeps picture 1's aspect - the ratio is used in Text → Image only.` : "auto: the enhancer's ratio (1:1 without it). A ratio: that shape at the megapixels. custom = exact width × height.";
    const asp = lockShape ? "auto" : aspSel.value, mp = Number(mpIn.value) || 16;
    mpSeg.setVal(mp);
    const custom = asp.startsWith("custom");
    customRow.style.display = custom ? "grid" : "none"; mpRow.style.display = custom ? "none" : "flex";
    let size = null, why = "";
    if (custom) { size = [snap32(+wIn.value), snap32(+hIn.value)]; why = "exact size"; }
    else if (RATIOS[asp]) { size = ratioSize(...RATIOS[asp], mp); why = `${asp} at ${mp} MP`; }
    else if (mode !== "Text to image") {
      const pics = picsOfPrompt(ps), f = filesOf(pics)[0], d = f && DIMS[f];
      if (socketSlots(pics)[1]) why = "picture 1's shape (socket - known after the run)";
      else if (d) { size = fitSize(d[0], d[1], mp); why = "picture 1's shape (whole picture, no crop)"; }
      else why = "picture 1's shape";
    } else if (ps && wval(ps, "prompt_enhancer", false)) why = "ratio chosen by the enhancer";
    else { size = ratioSize(1, 1, mp); why = "1:1 (auto)"; }
    if (size) {
      const [w, hh, cut] = clampSide(size), mpx = (w * hh) / 1048576;
      resBadge.textContent = `${w}×${hh} · ${mpx.toFixed(1)} MP`;
      resBadge.className = "h3is-badge" + (mpx > 20 ? " amber" : "");
      if (lockShape && aspSel.value !== "auto") why += ` (the '${aspSel.value}' setting is ignored: ${mode === "Character swap" ? "Swap" : "Edit"} keeps the photo's aspect)`;
      resNote.textContent = why + (cut ? " · shrunk to ComfyUI's 16384 px limit" : "") + (mpx > 20 ? " · above 20 MP is experimental" : "") + (mpx < 2 && mode !== "Character swap" ? " · below 2 MP faces and hands can break" : "");
    } else { resBadge.textContent = "auto"; resBadge.className = "h3is-badge mut"; resNote.textContent = why; }
    presetSeg.setVal(presetOf());
  }
  function showRender(r) { lastBadge.textContent = `${r.width}×${r.height} · seed ${r.seed} · ${r.seconds}s`; lastBadge.className = "h3is-badge green"; }
  o.on(window, PING, refreshRes);
  onConn(node, refreshRes);
  afterConfigure(node, () => {
    aspSel.value = W("aspect_ratio", "auto"); mpIn.value = W("megapixels", 16); wIn.value = W("width", 2048); hIn.value = W("height", 2048);
    stepsIn.value = W("steps", 6); cfgIn.value = W("cfg", 1); sampSel.value = W("sampler_name", "euler"); schedSel.value = W("scheduler", "simple");
    seedIn.value = W("seed", 0); ctrlSeg.setVal(wCtrl?.value === "fixed" ? "fixed" : "randomize");
    if (node.properties?._h3is_render) showRender(node.properties._h3is_render);
    showPreview();
    refreshRes();
  });
  const origExec = node.onExecuted;
  node.onExecuted = function (out) {
    origExec?.apply(this, arguments);
    const r = out?.h3img_render?.[0]; if (!r) return;
    node.properties = node.properties || {}; node.properties._h3is_render = r; showRender(r); notifyGraphChanged(node);
  };
  const dropNative = noNativePreview(node);
  o.on(api, "b_preview_with_metadata", dropNative);
  o.on(api, "executed", dropNative);
  applyInitialSize(node, 440, 1000);
  showPreview();
  refreshRes();
}

// =========================================================================== //
// 4. Output
// =========================================================================== //
function attachOutputUI(node) {
  const o = own(node);
  const root = makePanel(node, "h3is_output", 300);
  const W = (n, d) => wval(node, n, d);
  const meta = h("span.h3is-badge.mut", "Awaiting render");
  const prog = h("div.h3is-progress", h("i"));
  const stage = h("div.h3is-preview.h3is-stage.h3is-gbox");
  const viewSeg = makeSeg(node.properties?._h3is_view || "result", [["result", "Result"], ["compare", "Compare", "Move the mouse across the image: picture 1 ↔ result."], ["sbs", "Side by Side"]],
    (v) => { node.properties = node.properties || {}; node.properties._h3is_view = v; renderResult(); notifyGraphChanged(node); });
  const saveSw = makeSwitch(W("save_image", true) !== false, (v) => setW(node, "save_image", v), "Save to Output", "ON (default): saved in ComfyUI/output with the workflow inside the PNG. OFF: preview only.");
  const prefIn = h("input", { type: "text", value: W("filename_prefix", "H3Image/H3Image"), title: "Folder / name inside ComfyUI/output." });
  liveField(prefIn, node, "filename_prefix", { text: true });
  const finalTa = h("textarea", { rows: 4, readOnly: true, placeholder: "The exact prompt H3 read appears here after a run." });
  const useBtn = h("button.h3is-btn.sm", { type: "button", title: "Copy the final (enhanced) prompt into the Prompt Studio's prompt box.",
    onclick: () => { const ps = promptOfSampler(samplerOfOutput(node)); if (ps && finalTa.value) { setWidget(ps, "prompt", finalTa.value); ps.onConfigure?.({}); ping(); } } }, "Use as my prompt");
  const report = h("div.h3is-note", { style: { whiteSpace: "pre-wrap", fontFamily: "ui-monospace, Consolas, monospace", fontSize: "11px" } }, "");
  root.append(brand("Output", meta),
    h("div.h3is-card.grow", h("div.h3is-sec", h("span", "Result"), h("span.h3is-badge.mut", "workflow in PNG")), viewSeg, prog, stage,
      h("div.h3is-row", { style: { justifyContent: "space-between" } }, saveSw, h("div", { style: { flex: "1", maxWidth: "60%" } }, prefIn))),
    h("div.h3is-card", h("details", h("summary", "Final prompt · run report"), h("div", { style: { display: "flex", flexDirection: "column", gap: "6px", marginTop: "6px" } }, finalTa, h("div.h3is-row", useBtn), report))));

  let liveURL = null;
  const noteLine = h("div.h3is-note", "");
  stage.after?.(noteLine);
  // picture 1 for Compare / Side by Side: the one the run sent, else the linked Pictures node's first picture
  function sourceURL(r) {
    if (r?.source) return viewURL(r.source.filename, r.source.type || "temp", r.source.subfolder || "");
    if (r?.mode === "Text to image") return null;
    const f = filesOf(picsOfPrompt(promptOfSampler(samplerOfOutput(node))))[0];
    return f ? viewURL(f) : null;
  }
  function renderResult(live) {
    const r = node.properties?._h3is_last;
    const view = node.properties?._h3is_view || "result";
    viewSeg.setVal(view);
    clear(stage); noteLine.textContent = "";
    const out = live || (r?.image ? viewURL(r.image.filename, r.image.type || "output", r.image.subfolder || "") : null);
    if (!out) { stage.append(h("div.h3is-preview-empty", "The result shows here. Resize the node to enlarge it.")); return; }
    const src = sourceURL(live ? null : r) || (live ? sourceURL({}) : null);
    const right = live ? "Live" : "Result";
    if (view !== "result" && !src) noteLine.textContent = r?.mode === "Text to image" && !live
      ? "Nothing to compare: this was a Text → Image run (no picture 1)." : "Nothing to compare: no picture 1 in the Pictures node.";
    if (view === "compare" && src) {
      const box = h("div.h3is-cmp", h("img", { src }), h("img.top", { src: out }), h("div.bar"), h("span.lab", { style: { left: "6px" } }, "Picture 1"), h("span.lab", { style: { right: "6px" } }, right));
      box.addEventListener("pointermove", (e) => { const b = box.getBoundingClientRect(); box.style.setProperty("--cut", `${Math.min(100, Math.max(0, ((e.clientX - b.left) / b.width) * 100))}%`); });
      stage.append(box);
    } else if (view === "sbs" && src) {
      stage.append(h("div.h3is-sbs", h("div.h3is-sbs-cell", h("img", { src }), h("span.lab", "Picture 1")), h("div.h3is-sbs-cell", h("img", { src: out }), h("span.lab", right))));
    } else {
      const img = h("img", { src: out, title: live ? "Live sampling preview" : "Click to open full size" });
      if (!live) img.onclick = () => window.open(out, "_blank");
      stage.append(img);
    }
  }
  function apply(r) {
    meta.textContent = `${r.width}×${r.height}${r.seed != null ? ` · seed ${r.seed}` : ""}${r.seconds != null ? ` · ${r.seconds}s` : ""}`;
    meta.className = "h3is-badge green";
    finalTa.value = r.final_prompt || ""; report.textContent = r.report || "";
    renderResult();
  }
  // the panel shows the result, not ComfyUI's big preview under the node
  const dropNative = noNativePreview(node);

  const samplerId = () => { const s = samplerOfOutput(node); return s ? String(s.id) : null; };
  o.on(api, "b_preview_with_metadata", (e) => {
    const d = e.detail || {}, sid = samplerId();
    if (!sid || (String(d.nodeId) !== sid && String(d.displayNodeId) !== sid)) return;
    if (liveURL) URL.revokeObjectURL(liveURL);
    liveURL = URL.createObjectURL(d.blob); renderResult(liveURL);
  });
  o.on(api, "progress", (e) => {
    const d = e.detail || {}, sid = samplerId();
    if (!sid || String(d.node) !== sid) return;
    prog.firstChild.style.width = `${Math.round((100 * (d.value || 0)) / Math.max(1, d.max || 1))}%`;
    meta.textContent = `Sampling ${d.value}/${d.max}`; meta.className = "h3is-badge amber";
  });
  o.on(api, "executing", (e) => { const id = e.detail?.node ?? e.detail, sid = samplerId(); if (sid && String(id) === sid) { prog.firstChild.style.width = "2%"; meta.textContent = "Rendering…"; meta.className = "h3is-badge amber"; } });
  o.on(api, "execution_error", () => { if (meta.textContent.startsWith("Sampling") || meta.textContent === "Rendering…") { meta.textContent = "Error - see the console"; meta.className = "h3is-badge amber"; } });
  o.on(api, "execution_interrupted", () => { if (meta.textContent.startsWith("Sampling") || meta.textContent === "Rendering…") { meta.textContent = "Stopped"; meta.className = "h3is-badge mut"; renderResult(); } });

  afterConfigure(node, () => {
    saveSw.setVal(W("save_image", true) !== false); prefIn.value = W("filename_prefix", "H3Image/H3Image");
    if (node.properties?._h3is_last) apply(node.properties._h3is_last); else renderResult();
  });
  const origExec = node.onExecuted;
  node.onExecuted = function (out) {
    origExec?.apply(this, arguments);
    dropNative();
    const r = out?.h3img_result?.[0]; if (!r) return;
    node.properties = node.properties || {}; node.properties._h3is_last = r;
    prog.firstChild.style.width = "100%";
    if (liveURL) { URL.revokeObjectURL(liveURL); liveURL = null; }
    apply(r); notifyGraphChanged(node);
  };
  applyInitialSize(node, 560, 760);
  if (node.properties?._h3is_last) apply(node.properties._h3is_last); else renderResult();
}

app.registerExtension({
  name: "SatoDive.H3ImageStudio",
  nodeCreated(node) {
    const map = { [CLS.pics]: attachPicturesUI, [CLS.prompt]: attachPromptUI, [CLS.sampler]: attachSamplerUI, [CLS.output]: attachOutputUI };
    const fn = map[node.comfyClass];
    if (!fn) return;
    if (!node.color) { node.color = "#23262e"; node.bgcolor = "#1c1e24"; }
    attachTitleBarIcon(node);
    fn(node);
  },
});
