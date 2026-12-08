import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const CSS_ID = "satodive-h3image-css";

const STYLE = `
.h3is {
  --bg: #1c1e24;
  --card: #23262e;
  --inset: #15171c;
  --line: rgba(255, 255, 255, 0.08);
  --line-hi: rgba(255, 255, 255, 0.16);
  --text: #e6e9ef;
  --mut: #949ba8;
  --dim: #6b7280;
  --blue: #3b82f6;
  --blue-hi: #60a5fa;
  --green: #2ea043;
  --green-hi: #3fb950;
  --amber: #d97706;
  --red: #ef4444;
  box-sizing: border-box;
  width: 100%;
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  background: var(--bg);
  color: var(--text);
  border-radius: 8px;
  font: 13px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.h3is *, .h3is-modal * { box-sizing: border-box; }
.h3is::-webkit-scrollbar { width: 6px; }
.h3is::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.14); border-radius: 3px; }

.h3is-card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 7px;
  padding: 8px 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.h3is-sec {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  font: 600 10.5px/1 system-ui, sans-serif;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--mut);
  padding-bottom: 4px;
  border-bottom: 1px solid var(--line);
}
.h3is-brand {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 2px 2px 4px 2px;
}
.h3is-brand-link {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  text-decoration: none;
  color: var(--text);
  font: 650 12px/1 system-ui, sans-serif;
  letter-spacing: 0.02em;
  cursor: pointer;
  padding: 2px 6px 2px 2px;
  border-radius: 6px;
  transition: background 0.12s;
}
.h3is-brand-link:hover { background: rgba(255,255,255,0.07); }
.h3is-brand-link img {
  width: 22px;
  height: 22px;
  border-radius: 5px;
  object-fit: cover;
  display: block;
  border: 1px solid rgba(255,255,255,0.14);
}
.h3is-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}
.h3is-prop {
  display: grid;
  grid-template-columns: 108px minmax(0, 1fr);
  align-items: center;
  gap: 8px;
}
.h3is-prop.wide { grid-template-columns: 128px minmax(0, 1fr); }
.h3is-lbl {
  font-size: 12px;
  color: var(--mut);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.h3is input[type="text"],
.h3is input[type="number"],
.h3is select,
.h3is textarea {
  width: 100%;
  min-width: 0;
  background: var(--inset);
  color: var(--text);
  border: 1px solid var(--line);
  border-radius: 5px;
  padding: 5px 8px;
  font: 12.5px/1.35 system-ui, -apple-system, "Segoe UI", sans-serif;
  transition: border-color 0.12s;
}
.h3is textarea {
  resize: vertical;
  min-height: 54px;
  font-family: ui-monospace, "Cascadia Code", Consolas, monospace;
  font-size: 12px;
  line-height: 1.45;
}
.h3is input:focus, .h3is select:focus, .h3is textarea:focus {
  outline: none;
  border-color: var(--blue);
}

.h3is-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  background: #2b2f3a;
  color: var(--text);
  border: 1px solid var(--line-hi);
  border-radius: 5px;
  padding: 5px 10px;
  font: 500 12px/1.2 system-ui, sans-serif;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.12s, border-color 0.12s;
}
.h3is-btn:hover { background: #343947; border-color: rgba(255,255,255,0.26); }
.h3is-btn:disabled { opacity: 0.45; cursor: default; }
.h3is-btn.primary {
  background: var(--blue);
  border-color: transparent;
  color: #fff;
  font-weight: 600;
}
.h3is-btn.primary:hover { background: #2563eb; }
.h3is-btn.green {
  background: var(--green);
  border-color: transparent;
  color: #fff;
  font-weight: 600;
}
.h3is-btn.green:hover { background: #26893b; }
.h3is-btn.danger { color: #fca5a5; border-color: rgba(239,68,68,0.35); }
.h3is-btn.danger:hover { background: rgba(239,68,68,0.16); }
.h3is-btn.sm { padding: 3px 8px; font-size: 11.5px; }
.h3is-btn.full { width: 100%; }

.h3is-seg {
  display: flex;
  background: var(--inset);
  border: 1px solid var(--line);
  border-radius: 5px;
  overflow: hidden;
  width: 100%;
}
.h3is-seg button {
  flex: 1;
  background: transparent;
  color: var(--mut);
  border: 0;
  padding: 5px 8px;
  font: 500 12px/1.2 system-ui, sans-serif;
  cursor: pointer;
  transition: background 0.12s, color 0.12s;
}
.h3is-seg button + button { border-left: 1px solid var(--line); }
.h3is-seg button.on { background: var(--blue); color: #fff; font-weight: 600; }

.h3is-sw {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: transparent;
  border: 0;
  color: var(--mut);
  cursor: pointer;
  padding: 0;
  font: 600 11px/1 system-ui, sans-serif;
}
.h3is-sw i {
  width: 30px;
  height: 16px;
  border-radius: 9px;
  background: #3a3f4b;
  position: relative;
  display: inline-block;
  flex: none;
  transition: background 0.15s;
}
.h3is-sw i::after {
  content: "";
  position: absolute;
  top: 2px;
  left: 2px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #cbd5e1;
  transition: left 0.15s;
}
.h3is-sw.on i { background: var(--blue); }
.h3is-sw.on i::after { left: 16px; background: #fff; }
.h3is-sw.on span { color: var(--text); }

.h3is-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font: 600 11px/1 ui-monospace, Consolas, monospace;
  padding: 3px 7px;
  border-radius: 4px;
  background: rgba(59, 130, 246, 0.16);
  color: var(--blue-hi);
  white-space: nowrap;
}
.h3is-badge.green { background: rgba(46, 160, 67, 0.18); color: #6ee7b7; }
.h3is-badge.amber { background: rgba(217, 119, 6, 0.2); color: #fbbf24; }
.h3is-badge.mut { background: rgba(255, 255, 255, 0.06); color: var(--mut); }

.h3is-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  min-height: 24px;
}
.h3is-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  background: rgba(46, 160, 67, 0.22);
  border: 1px solid rgba(63, 185, 80, 0.35);
  color: #a7f3d0;
  border-radius: 4px;
  padding: 2px 7px;
  font: 500 11.5px/1.3 system-ui, sans-serif;
}
.h3is-pill button {
  background: transparent;
  border: 0;
  color: #a7f3d0;
  cursor: pointer;
  padding: 0 1px;
  font-size: 13px;
  line-height: 1;
}
.h3is-pill button:hover { color: #fff; }

.h3is-preview {
  width: 100%;
  background: var(--inset);
  border: 1px solid var(--line);
  border-radius: 6px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 140px;
  position: relative;
}
.h3is-preview img, .h3is-preview video {
  max-width: 100%;
  max-height: 240px;
  display: block;
  object-fit: contain;
  border: none;
  outline: none;
}
.h3is-preview video::-webkit-media-controls-panel,
.h3is-modal video::-webkit-media-controls-panel {
  background-image: none !important;
}
.h3is-card.grow {
  flex: 1 1 auto;
  min-height: 220px;
}
.h3is-preview.grow {
  flex: 1 1 auto;
  min-height: 180px;
  width: 100%;
}
.h3is-preview.grow video, .h3is-preview.grow img {
  width: 100%;
  height: 100%;
  flex: 1 1 auto;
  min-height: 0;
  max-height: none;
  object-fit: contain;
}
.h3is-preview-empty {
  color: var(--dim);
  font-size: 12px;
  padding: 28px 12px;
  text-align: center;
}

.h3is-review {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.45);
  border-radius: 6px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.h3is-note {
  font-size: 11.5px;
  color: var(--mut);
  line-height: 1.4;
}
.h3is-grid2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}
.h3is-grid3 {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 6px;
}

/* Modal (Prompt Selector inspired by look/prompt_selector.png) */
.h3is-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.65);
  backdrop-filter: blur(3px);
  z-index: 99999;
  display: flex;
  align-items: center;
  justify-content: center;
}
.h3is-modal {
  width: min(720px, 92vw);
  max-height: 82vh;
  background: #1e2128;
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 10px;
  box-shadow: 0 24px 64px rgba(0,0,0,0.65);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  color: #e6e9ef;
  font: 13px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif;
}
.h3is-modal-hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
  font-weight: 650;
  font-size: 14.5px;
}
.h3is-modal-body {
  padding: 12px 16px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.h3is-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.h3is-tab {
  background: #252932;
  color: #949ba8;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 6px;
  padding: 4px 10px;
  font-size: 12px;
  cursor: pointer;
}
.h3is-tab.on {
  background: rgba(59,130,246,0.2);
  border-color: #3b82f6;
  color: #fff;
  font-weight: 600;
}
.h3is-preset-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
}
.h3is-preset-card {
  background: #252932;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 8px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  cursor: pointer;
  transition: border-color 0.12s, background 0.12s;
}
.h3is-preset-card:hover {
  border-color: #3b82f6;
  background: #2a2f3a;
}
`;

if (!document.getElementById(CSS_ID)) {
  const st = document.createElement("style");
  st.id = CSS_ID;
  st.textContent = STYLE;
  document.head.appendChild(st);
}

const SATODIVE_ICON_URL = new URL("./satodive.png", import.meta.url).href;
const SATODIVE_YT_URL = "https://www.youtube.com/@SatoDive";
const SATODIVE_IMG = new Image();
SATODIVE_IMG.onload = () => app.graph?.setDirtyCanvas(true, true);
SATODIVE_IMG.src = SATODIVE_ICON_URL;

function attachTitleBarIcon(node) {
  function drawIcon(ctx, titleH) {
    if (!SATODIVE_IMG.complete || !SATODIVE_IMG.naturalWidth) return;
    const h = titleH || LiteGraph?.NODE_TITLE_HEIGHT || 30;
    const pad = 4;
    const sz = Math.max(14, h - pad * 2);
    const x = 6;
    const y = -h + pad;
    const r = sz / 2;
    ctx.save();
    ctx.beginPath();
    ctx.arc(x + r, y + r, r, 0, Math.PI * 2);
    ctx.closePath();
    ctx.clip();
    ctx.drawImage(SATODIVE_IMG, x, y, sz, sz);
    ctx.restore();
    ctx.save();
    ctx.beginPath();
    ctx.arc(x + r, y + r, r, 0, Math.PI * 2);
    ctx.strokeStyle = "rgba(255,255,255,0.28)";
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.restore();
  }

  // Replace LiteGraph's default gray dot on the top-left of the title bar
  node.onDrawTitleBox = function (ctx, height) {
    drawIcon(ctx, height);
    node._h3isTitleDrawn = true;
    return true;
  };

  // Fallback for LiteGraph / Vue-canvas builds that don't invoke onDrawTitleBox
  const origFg = node.onDrawForeground;
  node.onDrawForeground = function (ctx) {
    origFg?.apply(this, arguments);
    if (!node._h3isTitleDrawn) {
      drawIcon(ctx, LiteGraph?.NODE_TITLE_HEIGHT || 30);
    }
    node._h3isTitleDrawn = false;
  };

  // Clicking the top-left SatoDive icon on the title bar opens https://www.youtube.com/@SatoDive
  const origMouseDown = node.onMouseDown;
  node.onMouseDown = function (e, pos, canvas) {
    const titleH = LiteGraph?.NODE_TITLE_HEIGHT || 30;
    if (pos && pos[0] >= 2 && pos[0] <= titleH + 4 && pos[1] >= -titleH && pos[1] <= 0) {
      window.open(SATODIVE_YT_URL, "_blank", "noopener,noreferrer");
      return true;
    }
    return origMouseDown ? origMouseDown.apply(this, arguments) : false;
  };
}

// Null-safe DOM builder
function h(tag, attrs, ...kids) {
  const [name, ...cls] = tag.split(".");
  const el = document.createElement(name || "div");
  if (cls.length) el.className = cls.join(" ");
  if (attrs && (typeof attrs !== "object" || attrs instanceof Node || Array.isArray(attrs))) {
    kids.unshift(attrs);
    attrs = null;
  }
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "style" && typeof v === "object") Object.assign(el.style, v);
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else if (k in el) el[k] = v;
    else el.setAttribute(k, v === true ? "" : String(v));
  }
  for (const c of kids.flat(Infinity)) {
    if (c != null && c !== false) el.append(c instanceof Node ? c : String(c));
  }
  return el;
}

function clear(el) {
  while (el.firstChild) el.firstChild.remove();
  return el;
}

// Canvas navigation over DOM panels (CLAUDE.md):
// Wheel zooms canvas (Alt+wheel scrolls panel); middle-drag pans canvas; keys never trigger canvas hotkeys
function attachCanvasNav(root) {
  root.addEventListener("wheel", (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.altKey) {
      root.scrollBy({ top: e.deltaY || e.deltaX });
      return;
    }
    app.canvas?.canvas?.dispatchEvent(
      new WheelEvent("wheel", {
        bubbles: true,
        cancelable: true,
        clientX: e.clientX,
        clientY: e.clientY,
        deltaX: e.deltaX,
        deltaY: e.deltaY,
        deltaMode: e.deltaMode,
        ctrlKey: e.ctrlKey,
        shiftKey: e.shiftKey,
        metaKey: e.metaKey,
      })
    );
  }, { passive: false, capture: true });

  root.addEventListener("pointerdown", (e) => {
    if (e.button !== 1) return;
    const ds = app.canvas?.ds;
    if (!ds) return;
    e.preventDefault();
    const x0 = e.clientX;
    const y0 = e.clientY;
    const ox = ds.offset[0];
    const oy = ds.offset[1];
    const move = (ev) => {
      ds.offset[0] = ox + (ev.clientX - x0) / ds.scale;
      ds.offset[1] = oy + (ev.clientY - y0) / ds.scale;
      app.canvas.setDirty(true, true);
    };
    const up = () => {
      window.removeEventListener("pointermove", move, true);
      window.removeEventListener("pointerup", up, true);
    };
    window.addEventListener("pointermove", move, true);
    window.addEventListener("pointerup", up, true);
  }, { capture: true });

  for (const ev of ["keydown", "keyup", "keypress"]) {
    root.addEventListener(ev, (e) => e.stopPropagation());
  }
}

function getWidget(node, name) {
  return (node.widgets || []).find((w) => w.name === name);
}

let _h3isChangeTimer = null;
function notifyGraphChanged(node, immediate = false) {
  const g = node?.graph || app.graph;
  g?.setDirtyCanvas(true, true);
  const fire = () => {
    try {
      g?.change?.();
      app.canvas?.graph?.change?.();
    } catch {}
  };
  if (immediate) {
    clearTimeout(_h3isChangeTimer);
    fire();
    return;
  }
  clearTimeout(_h3isChangeTimer);
  _h3isChangeTimer = setTimeout(fire, 50);
}

function applyInitialSize(node, defW, defH) {
  const saved = node.properties?._h3is_size;
  if (Array.isArray(saved) && saved.length === 2 && saved[0] >= 180 && saved[1] >= 180) {
    node.setSize([saved[0], saved[1]]);
  } else if (!node.size || (node.size[0] <= 220 && node.size[1] <= 180)) {
    node.setSize([defW, defH]);
  }
  const origResize = node.onResize;
  node.onResize = function (size) {
    origResize?.apply(this, arguments);
    if (size && size[0] >= 180 && size[1] >= 180) {
      node.properties = node.properties || {};
      node.properties._h3is_size = [Math.round(size[0]), Math.round(size[1])];
      notifyGraphChanged(node);
    }
  };
}

function restoreSavedSize(node, info) {
  const sz = (Array.isArray(info?.size) && info.size.length === 2 && info.size[0] >= 180 && info.size[1] >= 180)
    ? info.size
    : node.properties?._h3is_size;
  if (Array.isArray(sz) && sz.length === 2 && sz[0] >= 180 && sz[1] >= 180) {
    node.setSize([Math.round(sz[0]), Math.round(sz[1])]);
  }
}

function persistTextareaHeight(node, ta, key) {
  const lsKey = `h3is_ta_${node.comfyClass || "node"}_${key}`;
  const apply = () => {
    const saved = node.properties?._h3is_ta_heights?.[key] || Number(localStorage.getItem(lsKey) || 0);
    if (saved && saved >= 48) {
      ta.style.height = `${Math.round(saved)}px`;
    }
  };
  apply();
  const saveNow = () => {
    if (!ta.style.height) return;
    const px = Math.round(parseFloat(ta.style.height) || ta.getBoundingClientRect().height || 0);
    if (px >= 48) {
      node.properties = node.properties || {};
      node.properties._h3is_ta_heights = node.properties._h3is_ta_heights || {};
      if (node.properties._h3is_ta_heights[key] !== px) {
        node.properties._h3is_ta_heights[key] = px;
        try { localStorage.setItem(lsKey, String(px)); } catch {}
        notifyGraphChanged(node);
      }
    }
  };
  ta.addEventListener("pointerup", saveNow);
  ta.addEventListener("mouseup", saveNow);
  let ro = null;
  if (typeof ResizeObserver !== "undefined") {
    ro = new ResizeObserver(() => {
      if (ta.style.height) saveNow();
    });
    ro.observe(ta);
  }
  return { restore: apply, disconnect: () => ro?.disconnect() };
}

function setWidget(node, name, val) {
  const w = getWidget(node, name);
  if (!w) return;
  w.value = val;
  if (typeof w.callback === "function") w.callback(val);
  notifyGraphChanged(node);
}

function hideAllWidgets(node) {
  for (const w of node.widgets || []) {
    if (w.name && w.name.startsWith("h3is_panel")) continue;
    w.hidden = true;
    if (w.options) w.options.hidden = true;
  }
}

function makeSwitch(on, onChange, label = "", tip = "") {
  const btn = h(
    "button.h3is-sw" + (on ? ".on" : ""),
    { type: "button", title: tip || label || (on ? "ON — click to disable" : "OFF — click to enable") },
    h("i"),
    h("span", label || (on ? "ON" : "OFF"))
  );
  btn.onclick = () => {
    const next = !btn.classList.contains("on");
    btn.classList.toggle("on", next);
    if (!label) btn.querySelector("span").textContent = next ? "ON" : "OFF";
    onChange(next);
  };
  btn.setVal = (v) => {
    btn.classList.toggle("on", !!v);
    if (!label) btn.querySelector("span").textContent = v ? "ON" : "OFF";
  };
  return btn;
}

function makeSeg(value, opts, onChange) {
  const wrap = h("div.h3is-seg");
  const btns = [];
  for (const item of opts) {
    const [v, lbl, tip] = item;
    const b = h("button", { type: "button", title: tip || "", className: v === value ? "on" : "" }, lbl);
    b.onclick = () => {
      for (const x of btns) x.classList.toggle("on", x === b);
      onChange(v);
    };
    btns.push(b);
    wrap.append(b);
  }
  wrap.setVal = (val) => {
    opts.forEach(([v], i) => btns[i].classList.toggle("on", v === val));
  };
  return wrap;
}

