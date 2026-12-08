"""Regenerate workflows/*.json from the live node definitions (widget order always matches the nodes).

    COMFYUI_PATH=<ComfyUI> python_embeded/python.exe tools/make_workflows.py

One graph, 6 nodes: Load Diffusion Model, Load CLIP, Load VAE, LoraLoaderModelOnly (swap LoRA -> swap_model), Load CLIP
(prompt-writer LLM -> enhancer_clip) and the H3 Image Studio. workflows/H3_Image_Studio.json is the main one; workflows/examples/ holds the same graph preset to
the three official Comfy-Org templates (text to image, edit, character swap).
"""

import asyncio
import glob
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests"))
import validate_workflows as V  # noqa: E402  (CPU args + sys.path)

import nodes  # noqa: E402

OUT = os.path.join(V.PACK, "workflows")
HERE = os.path.dirname(os.path.abspath(__file__))

# the files of the official Comfy-Org workflows, under the names they have on this PC
MODEL = "Minimax_H3_image_pruned_int8_convrot.safetensors"
TEXT_ENCODER = "Minimax_H3_Qwen3vl_32b__nvfp4_awq.safetensors"
VAE = "Minimax_h3_image_vae_fp16.safetensors"
PE_LLM = "Qwen3.5_9b_w4a8_gptq_(for_Minimax_Image).safetensors"
SWAP_LORA = "h3_image_character_swap_v1.safetensors"
SWAP_LORA_URL = ("https://huggingface.co/akatz-ai/MiniMax-H3-Image-Character-Swap-LoRA/resolve/main/"
                 "h3_image_character_swap_v1.safetensors")

T2I_PROMPT = open(os.path.join(HERE, "t2i_example_prompt.txt"), encoding="utf-8").read().strip()
EDIT_PROMPT = ("Replace the vintage yellow taxi in <Picture 1> with a pastel pink ice-cream truck with a scalloped "
               "awning and a glowing service window, sitting in the same side profile at the curb.")
SWAP_PROMPT = "Swap the human in <Picture 1> with human <Picture 2>, also update the human in the mirror"

NOTE = (
    "# H3 Image Studio - start here\n\n"
    "**One workflow, every mode.** Switch **Mode** in the Studio: *Text → Image*, *Edit*, *Character Swap*. "
    "Nothing to rewire.\n\n"
    "- **Pictures**: upload / drop them in the Studio's picture strip (order = `<Picture 1>`, `<Picture 2>`...). "
    "They can all stay loaded: Text → Image sends none (unless the prompt names them), Edit sends picture 1, "
    "Swap sends 1 + 2. Dimmed tiles are not sent.\n"
    "- **Character Swap** renders with the model through the **LoraLoaderModelOnly** (the swap LoRA). ComfyUI only "
    "runs that node in Swap mode.\n"
    "- **Prompt Enhancer**: optional (OFF by default); the LLM loads only when it is ON.\n"
    "- **Size**: 16 MP = native. 4 MP is much faster on a 12 GB GPU. The swap LoRA was tested at 1 MP.\n\n"
    "## Models (ComfyUI/models)\n"
    "- diffusion_models: [minimax_h3_image_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/"
    "resolve/main/diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors)\n"
    "- text_encoders: [qwen3vl_32b_minimax_h3](https://huggingface.co/Comfy-Org/MiniMax-H3/tree/main/text_encoders) "
    "(Load CLIP type **minimax**)\n"
    "- vae: [minimax_h3_image_vae_fp16](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/resolve/main/vae/"
    "minimax_h3_image_vae_fp16.safetensors)\n"
    f"- loras: [h3_image_character_swap_v1]({SWAP_LORA_URL}) (155 MB, by Akatz). ComfyUI checks every loader's file "
    "before a run: until you have it, **bypass the LoRA node (Ctrl+B)** to use Text → Image / Edit\n"
    "- prompt enhancer (optional): [qwen3.5_9b_w4a8_gptq](https://huggingface.co/Comfy-Org/Qwen3.5/resolve/main/"
    "text_encoders/qwen3.5_9b_w4a8_gptq.safetensors)\n")

PANEL_DARK = ("#23262e", "#1c1e24")


def values(class_type, given):
    out = []
    for name, kind, options in V.widget_layout(class_type):
        out.append(given.get("control_after_generate", "randomize") if kind == "CONTROL" else given[name])
    return out


def defaults(class_type):
    return {name: opts["default"] for name, kind, opts, options in V.input_specs(class_type) if "default" in opts}


class WF:
    def __init__(self):
        self.nodes, self.links, self.nid, self.lid = [], [], 0, 0

    def node(self, type_, pos, size, widgets=None, title=None, inputs=(), outputs=(), color=None, props=None):
        self.nid += 1
        n = {"id": self.nid, "type": type_, "pos": list(pos), "size": list(size), "flags": {}, "order": self.nid - 1,
             "mode": 0, "inputs": [{"name": i, "type": t, "link": None} for i, t in inputs],
             "outputs": [{"name": o, "type": t, "links": []} for o, t in outputs],
             "properties": dict(props or {}), "widgets_values": widgets if widgets is not None else []}
        if title:
            n["title"] = title
        if color:
            n["color"], n["bgcolor"] = color
        self.nodes.append(n)
        return n

    def link(self, a, slot_a, b, input_name):
        self.lid += 1
        t = a["outputs"][slot_a]["type"]
        slot_b = next(i for i, x in enumerate(b["inputs"]) if x["name"] == input_name)
        b["inputs"][slot_b]["link"] = self.lid
        a["outputs"][slot_a]["links"].append(self.lid)
        self.links.append([self.lid, a["id"], slot_a, b["id"], slot_b, t])

    def dump(self, path):
        groups = [{"title": "Models (native ComfyUI loaders)", "bounding": [20, -40, 420, 790], "color": "#3f789e",
                   "font_size": 22, "flags": {}}]
        wf = {"id": str(uuid.uuid4()), "revision": 0, "last_node_id": self.nid, "last_link_id": self.lid,
              "nodes": self.nodes, "links": self.links, "groups": groups, "config": {},
              "extra": {"ds": {"scale": 0.7, "offset": [80, 420]}}, "version": 0.4}
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(wf, f, indent=2, ensure_ascii=False)
        print("wrote", os.path.relpath(path, V.PACK))


def build(path, cfg):
    w = WF()
    w.node("MarkdownNote", (20, -420), (980, 360), [NOTE], title="Start here")
    unet = w.node("UNETLoader", (40, 0), (380, 110), [MODEL, "default"], title="Load Diffusion Model (H3 Image)",
                  outputs=[("MODEL", "MODEL")])
    clip = w.node("CLIPLoader", (40, 150), (380, 130), [TEXT_ENCODER, "minimax", "default"],
                  title="Load CLIP (Qwen3-VL 32B, minimax)", outputs=[("CLIP", "CLIP")])
    vae = w.node("VAELoader", (40, 320), (380, 80), [VAE], title="Load VAE (H3 Image)", outputs=[("VAE", "VAE")])
    lora = w.node("LoraLoaderModelOnly", (40, 440), (380, 110), [SWAP_LORA, 1.0],
                  title="Character Swap LoRA (used in Swap mode only)", inputs=[("model", "MODEL")],
                  outputs=[("MODEL", "MODEL")],
                  props={"models": [{"name": SWAP_LORA, "url": SWAP_LORA_URL, "directory": "loras"}]})
    pe = w.node("CLIPLoader", (40, 590), (380, 130), [PE_LLM, "minimax", "default"],
                title="Prompt Writer LLM (Load CLIP, Qwen3.5 9B)", outputs=[("CLIP", "CLIP")])

    def vals(cls, given):
        d = defaults(cls)
        d.update(given)
        return values(cls, d)
    pics = w.node(V.PICS, (470, 0), (380, 560), vals(V.PICS, {"picture_files": cfg["picture_files"]}),
                  title="H3 Image Pictures - SatoDive", inputs=[("images.image_1", "IMAGE")],
                  outputs=[("pictures", "H3_IMAGE_PICTURES"), ("picture_1", "IMAGE")], color=PANEL_DARK)
    ps = w.node(V.PROMPT, (880, 0), (500, 900), vals(V.PROMPT, cfg["prompt"]), title="H3 Image Prompt Studio - SatoDive",
                inputs=[("pictures_in", "H3_IMAGE_PICTURES"), ("enhancer_clip", "CLIP")],
                outputs=[("prompt", "H3_IMAGE_PROMPT"), ("final_prompt", "STRING")], color=PANEL_DARK)
    sa = w.node(V.STUDIO, (1410, 0), (440, 1000), vals(V.STUDIO, cfg["sampler"]), title="H3 Image Sampler - SatoDive",
                inputs=[("model", "MODEL"), ("clip", "CLIP"), ("vae", "VAE"), ("prompt", "H3_IMAGE_PROMPT"),
                        ("swap_model", "MODEL")],
                outputs=[("image", "IMAGE"), ("source", "IMAGE"), ("info", "H3_IMAGE_INFO")], color=PANEL_DARK)
    out = w.node(V.OUTPUT, (1880, 0), (560, 760), vals(V.OUTPUT, cfg["output"]), title="H3 Image Output - SatoDive",
                 inputs=[("image", "IMAGE"), ("source", "IMAGE"), ("info", "H3_IMAGE_INFO")], color=PANEL_DARK)
    w.link(unet, 0, sa, "model")
    w.link(unet, 0, lora, "model")
    w.link(lora, 0, sa, "swap_model")
    w.link(clip, 0, sa, "clip")
    w.link(vae, 0, sa, "vae")
    w.link(pe, 0, ps, "enhancer_clip")
    w.link(pics, 0, ps, "pictures_in")
    w.link(ps, 0, sa, "prompt")
    w.link(sa, 0, out, "image")
    w.link(sa, 1, out, "source")
    w.link(sa, 2, out, "info")
    w.dump(path)


async def main():
    nodes.init_builtin_extra_nodes() if hasattr(nodes, "init_builtin_extra_nodes") else None
    await nodes.init_extra_nodes(init_custom_nodes=False, init_api_nodes=False)
    await nodes.load_custom_node(V.PACK)
    for old in glob.glob(os.path.join(OUT, "*.json")) + glob.glob(os.path.join(OUT, "examples", "*.json")):
        os.remove(old)
    def cfg(mode, prompt, files, pe, aspect, mp, seed, prefix, style="Detailed sections"):
        return {"picture_files": files,
                "prompt": {"mode": mode, "prompt": prompt, "prompt_enhancer": pe, "enhancer_llm": "None",
                           "writer_style": style},
                "sampler": {"aspect_ratio": aspect, "megapixels": mp, "seed": seed},
                "output": {"filename_prefix": prefix}}
    swap = cfg("Character swap", SWAP_PROMPT, "h3_char_swap_source.png\nh3_char_swap_reference.png", False, "auto",
               1.0, 0, "H3Image/swap")
    build(os.path.join(OUT, "H3_Image_Studio.json"), swap)
    build(os.path.join(OUT, "examples", "H3_Image_Text_to_Image.json"),
          cfg("Text to image", T2I_PROMPT, "", True, "1:1", 16.0, 42, "H3Image/t2i", style="Official MiniMax"))
    build(os.path.join(OUT, "examples", "H3_Image_Edit.json"),
          cfg("Edit (pictures)", EDIT_PROMPT, "vintage_yellow_taxi.png", True, "auto", 16.0, 0, "H3Image/edit"))
    build(os.path.join(OUT, "examples", "H3_Image_Character_Swap.json"), swap)

if __name__ == "__main__":
    asyncio.run(main())
