"""Validate the shipped workflows: widget layout of this pack's nodes, wiring, and ComfyUI's own validate_prompt.

The UI workflow is converted to an API prompt like the frontend does. Model and input files named in the
workflows are created EMPTY in temporary folders, so nothing is loaded and your models folder is never touched.

    COMFYUI_PATH=<ComfyUI> python_embeded/python.exe tests/validate_workflows.py
"""

import asyncio
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiny_h3img  # noqa: F401,E402  (sys.path + CPU args)

import folder_paths  # noqa: E402
import nodes  # noqa: E402
import execution  # noqa: E402

PACK = tiny_h3img.PACK
WF_DIR = os.path.join(PACK, "workflows")
PICS, PROMPT, STUDIO, OUTPUT, WRITER = ("H3ImagePictures_SatoDive", "H3ImagePromptStudio_SatoDive", "H3ImageSampler_SatoDive",
                                       "H3ImageOutput_SatoDive", "H3ImagePromptWriter_SatoDive")
OURS = (PICS, PROMPT, STUDIO, OUTPUT, WRITER)
FILE_WIDGETS = {"UNETLoader": [("diffusion_models", "unet_name")], "CLIPLoader": [("text_encoders", "clip_name")],
                "VAELoader": [("vae", "vae_name")], "LoraLoaderModelOnly": [("loras", "lora_name")],
                PROMPT: [("text_encoders", "enhancer_llm")], "LoadImage": [("input", "image")]}


def file_widgets(class_type):
    if class_type not in FILE_WIDGETS:
        return []
    names = [w[0] for w in widget_layout(class_type)]
    return [(folder, names.index(name)) for folder, name in FILE_WIDGETS.get(class_type, []) if name in names]
WIDGET_TYPES = {"INT", "FLOAT", "STRING", "BOOLEAN", "COMBO"}
UI_ONLY = {"MarkdownNote", "Note"}
MAX_WORKING_NODES = 9   # 5 native loaders + 4 SatoDive nodes


def input_specs(class_type):
    cls = nodes.NODE_CLASS_MAPPINGS[class_type]
    if hasattr(cls, "GET_NODE_INFO_V1"):
        info = cls.GET_NODE_INFO_V1()
        spec, order = info["input"], info["input_order"]
    else:
        spec = cls.INPUT_TYPES()
        order = {s: list(spec.get(s, {}).keys()) for s in ("required", "optional")}
    out = []
    for section in ("required", "optional"):
        for name in order.get(section, []):
            s = spec[section][name]
            kind = "COMBO" if isinstance(s[0], list) else str(s[0])
            opts = s[1] if len(s) > 1 and isinstance(s[1], dict) else {}
            out.append((name, kind, opts, s[0] if isinstance(s[0], list) else (opts.get("options") if kind == "COMBO"
                                                                                else None)))
    return out


def widget_layout(class_type):
    layout = []
    for name, kind, opts, options in input_specs(class_type):
        if kind in WIDGET_TYPES and not opts.get("forceInput"):
            layout.append((name, kind, options))
            if opts.get("control_after_generate"):
                layout.append(("control_after_generate", "CONTROL", None))
    return layout


def to_api(wf):
    by_id = {n["id"]: n for n in wf["nodes"]}
    links = {l[0]: l for l in wf["links"]}
    prompt = {}
    for n in wf["nodes"]:
        if n["type"] in UI_ONLY or n.get("mode", 0) != 0:
            continue
        inputs = {}
        vals = list(n.get("widgets_values") or [])
        for (name, kind, _), v in zip(widget_layout(n["type"]), vals):
            if kind != "CONTROL":
                inputs[name] = v
        for name, kind, _, _ in input_specs(n["type"]):
            if kind == "IMAGECOMPARE":       # not saved in the workflow; the frontend queues {"__value__": ["", ""]}
                inputs[name] = {"__value__": ["", ""]}
        for i in n.get("inputs", []):
            if i.get("link") is not None:
                l = links[i["link"]]
                if by_id[l[1]].get("mode", 0) == 0:
                    inputs[i["name"]] = [str(l[1]), l[2]]
        prompt[str(n["id"])] = {"class_type": n["type"], "inputs": inputs}
    return prompt


def layout_problems(wf):
    out = []
    for n in wf["nodes"]:
        if n["type"] not in OURS:
            continue
        vals = list(n.get("widgets_values") or [])
        layout = widget_layout(n["type"])
        if len(vals) != len(layout):
            out.append(f"#{n['id']} {n['type']}: {len(vals)} widget values for {len(layout)} widgets")
            continue
        for (name, kind, options), v in zip(layout, vals):
            file_combo = any(layout.index((name, kind, options)) == i for _, i in file_widgets(n["type"]))
            if kind == "COMBO" and options is not None and v not in options and not file_combo:
                out.append(f"#{n['id']} {n['type']}: {name}={v!r} is not an option")
            elif kind == "BOOLEAN" and not isinstance(v, bool):
                out.append(f"#{n['id']} {n['type']}: {name}={v!r} is not a boolean")
            elif kind in ("INT", "FLOAT") and (isinstance(v, bool) or not isinstance(v, (int, float))):
                out.append(f"#{n['id']} {n['type']}: {name}={v!r} is not a number")
            elif kind == "CONTROL" and v not in ("fixed", "increment", "decrement", "randomize"):
                out.append(f"#{n['id']} {n['type']}: control_after_generate={v!r}")
    return out


def wiring_problems(wf):
    out = []
    types = {n["id"]: n["type"] for n in wf["nodes"]}
    working = [n for n in wf["nodes"] if n["type"] not in UI_ONLY]
    if len(working) > MAX_WORKING_NODES:
        out.append(f"{len(working)} working nodes (max {MAX_WORKING_NODES})")
    ours = [n for n in working if n["type"] in OURS]
    if len(ours) > 4:
        out.append(f"{len(ours)} SatoDive nodes (max 4)")
    src = lambda link: types[next(l for l in wf["links"] if l[0] == link)[1]]
    expect = {STUDIO: [("model", "UNETLoader"), ("clip", "CLIPLoader"), ("vae", "VAELoader"), ("prompt", PROMPT),
                       ("swap_model", "LoraLoaderModelOnly")],
              PROMPT: [("pictures_in", PICS), ("enhancer_clip", "CLIPLoader")],
              OUTPUT: [("image", STUDIO), ("source", STUDIO), ("info", STUDIO)]}
    for n in wf["nodes"]:
        got = {i["name"]: i.get("link") for i in n.get("inputs", []) if i.get("link") is not None}
        for need, cls in expect.get(n["type"], []):
            if need not in got:
                out.append(f"{n['type']} '{need}' is not connected")
            elif src(got[need]) != cls:
                out.append(f"{n['type']} '{need}' comes from {src(got[need])}, expected {cls}")
    pics = next((n for n in wf["nodes"] if n["type"] == PICS), None)
    ps = next((n for n in wf["nodes"] if n["type"] == PROMPT), None)
    if ps:
        mode = dict(zip([w[0] for w in widget_layout(PROMPT)], ps["widgets_values"]))["mode"]
        files = []
        if pics:
            files = [x for x in str(dict(zip([w[0] for w in widget_layout(PICS)], pics["widgets_values"]))
                                    .get("picture_files", "")).splitlines() if x.strip()]
        need = {"Edit (pictures)": 1, "Character swap": 2}.get(mode, 0)
        if len(files) < need:
            out.append(f"{mode} needs {need} pictures, {len(files)} given")
    return out


async def main():
    nodes.init_builtin_extra_nodes() if hasattr(nodes, "init_builtin_extra_nodes") else None
    await nodes.init_extra_nodes(init_custom_nodes=False, init_api_nodes=False)
    await nodes.load_custom_node(PACK)
    missing = [c for c in OURS if c not in nodes.NODE_CLASS_MAPPINGS]
    if missing:
        print("FAIL pack nodes not registered:", missing)
        sys.exit(1)
    tmp = tempfile.mkdtemp(prefix="h3img_models_")
    inp = tempfile.mkdtemp(prefix="h3img_input_")
    folder_paths.set_input_directory(inp)
    for folder in ("diffusion_models", "text_encoders", "vae", "loras"):
        os.makedirs(os.path.join(tmp, folder), exist_ok=True)
        folder_paths.add_model_folder_path(folder, os.path.join(tmp, folder), is_default=True)
    ok_all = True
    names = sorted(os.path.relpath(os.path.join(d, f), WF_DIR) for d, _, fs in os.walk(WF_DIR) for f in fs
                   if f.endswith(".json"))
    for fname in names:
        wf = json.load(open(os.path.join(WF_DIR, fname), encoding="utf-8"))
        for n in wf["nodes"]:
            vals = n.get("widgets_values") or []
            for folder, i in file_widgets(n["type"]):
                if i < len(vals) and isinstance(vals[i], str) and vals[i] and vals[i] != "None":
                    base = inp if folder == "input" else os.path.join(tmp, folder)
                    open(os.path.join(base, vals[i]), "a").close()
            if n["type"] == PICS:
                vals = dict(zip([w[0] for w in widget_layout(PICS)], n["widgets_values"]))
                for f in str(vals.get("picture_files", "")).splitlines():
                    if f.strip():
                        open(os.path.join(inp, f.strip()), "a").close()
        getattr(folder_paths, "filename_list_cache", {}).clear()
        problems = layout_problems(wf) + wiring_problems(wf)
        prompt = to_api(wf)
        valid = await execution.validate_prompt("check", prompt, None)
        ok, err, outputs, node_errors = valid[0], valid[1], valid[2], valid[3]
        if not ok or node_errors:
            problems.append(f"validate_prompt: {err} {json.dumps(node_errors)[:1200]}")
        expected = {k for k, v in prompt.items() if getattr(nodes.NODE_CLASS_MAPPINGS[v["class_type"]],
                                                            "OUTPUT_NODE", False)
                    or (hasattr(nodes.NODE_CLASS_MAPPINGS[v["class_type"]], "GET_SCHEMA")
                        and nodes.NODE_CLASS_MAPPINGS[v["class_type"]].GET_SCHEMA().is_output_node)}
        if expected - set(map(str, outputs)):
            problems.append(f"output nodes not validated: {sorted(expected - set(map(str, outputs)))}")
        status = "PASS" if not problems else "FAIL"
        ok_all &= not problems
        print(f"{status} {fname}: {len(prompt)} working nodes, outputs {outputs}")
        for p in problems:
            print("    ", p)
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    asyncio.run(main())
