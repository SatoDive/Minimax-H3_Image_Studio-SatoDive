"""H3 Image Studio - SatoDive: the pieces behind the nodes (no node classes here, so the logic is testable).

    sizes          the canvas: aspect ratio x megapixels (like ResolutionSelector), or picture 1 scaled to megapixels
                   then cut to a multiple of 32 (like 'scale total pixels' + 'scale to multiple')
    prompt enhancer the official MiniMax H3 Image PE templates, run on a Qwen LLM (TextGenerateV2's own path), JSON
                   answer parsed (expanded_caption + aspect ratio). Never stops the render: on any failure the
                   user's prompt is used and the report says why.
    pictures       which connected pictures reach the model (by mode + the <Picture N> the prompt names)
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re

import torch

import comfy.utils

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.path.join(HERE, "prompts")
MULTIPLE = 32                      # the H3 Image canvas grid (CANVAS_MULTIPLE in comfy_extras/nodes_minimax_h3.py)

MODE_T2I = "Text to image"
MODE_EDIT = "Edit (pictures)"
MODE_SWAP = "Character swap"
MODES = [MODE_T2I, MODE_EDIT, MODE_SWAP]

ASPECT_AUTO = "auto"
ASPECT_CUSTOM = "custom (width x height)"
# the ratios of the official T2I enhancer + ResolutionSelector's 21:9
RATIOS = {"1:1": (1, 1), "4:5": (4, 5), "5:4": (5, 4), "3:4": (3, 4), "4:3": (4, 3), "2:3": (2, 3), "3:2": (3, 2),
          "9:16": (9, 16), "16:9": (16, 9), "21:9": (21, 9)}
ASPECTS = [ASPECT_AUTO] + list(RATIOS) + [ASPECT_CUSTOM]
MAX_REFS = 16                      # MiniMax H3 Image takes up to 16 reference pictures

PICS_AUTO = "by mode + prompt"
PICS_ALL = "all connected"
PICS_NONE = "none"
PICTURE_CHOICES = [PICS_AUTO, PICS_ALL, PICS_NONE]
MODE_MIN_PICTURES = {MODE_T2I: 0, MODE_EDIT: 1, MODE_SWAP: 2}


# Reference picture size (per picture). Auto = ComfyUI's official MiniMax H3 Image rule (VAE copy with its short
# edge in 1024-2048 px). The model packs every reference with its own position grid, so other sizes are valid;
# MiniMax's API accepts reference sides of 128-8192 px - every choice stays inside that.
REF_AUTO, REF_MATCH, REF_X2, REF_MAX = "auto", "match", "x2", "max"
REF_SIZES = [REF_AUTO, REF_MATCH, REF_X2, REF_MAX]
REF_MIN_SIDE, REF_MAX_SIDE = 128, 8192


def parse_picture_sizes(text: str, n: int) -> list[str]:
    """picture_sizes widget: one choice per line, in picture order; missing / unknown -> auto."""
    rows = [ln.strip().lower() for ln in str(text or "").splitlines()]
    return [(rows[i] if i < len(rows) and rows[i] in REF_SIZES else REF_AUTO) for i in range(n)]


def ref_size(w: int, h: int, choice: str, canvas_w: int, canvas_h: int) -> tuple[int, int]:
    """Size the VAE reference copy of one picture is encoded at."""
    if choice == REF_MATCH or choice == REF_X2:
        area = canvas_w * canvas_h * (2 if choice == REF_X2 else 1)
        s = math.sqrt(area / (w * h))
    elif choice == REF_MAX:
        s = 1.0
    else:                                             # auto: short edge into [1024, 2048] (official)
        s = min(max(min(w, h), 1024), 2048) / min(w, h)
    nw, nh = w * s, h * s
    big = max(nw, nh) / REF_MAX_SIDE                  # keep every side inside 128..8192
    if big > 1:
        nw, nh = nw / big, nh / big
    small = REF_MIN_SIDE / min(nw, nh)
    if small > 1:
        nw, nh = nw * small, nh * small
    return snap(nw), snap(nh)


def parse_picture_files(text: str) -> list[str]:
    """The Studio's picture_files widget: one input-folder file per line (the panel writes it); '#' lines skipped."""
    return [ln.strip() for ln in str(text or "").splitlines() if ln.strip() and not ln.strip().startswith("#")]


def merge_pictures(files: list, sockets: dict) -> list:
    """Slot N = socket image_N when connected, else the Nth picture file. Gaps are closed (order kept)."""
    n = max([len(files)] + [int(k.rsplit("_", 1)[-1]) for k in sockets if str(k).rsplit("_", 1)[-1].isdigit()])
    out = []
    for i in range(1, n + 1):
        item = sockets.get(f"image_{i}")
        if item is None and i <= len(files):
            item = files[i - 1]
        if item is not None:
            out.append(item)
    return out[:MAX_REFS]


def pick(files: list[str], *groups: tuple[str, ...], avoid: tuple[str, ...] = ()) -> str | None:
    """First file whose lower-case name has every keyword of a group (groups tried in order)."""
    for group in groups:
        for f in files:
            low = f.lower()
            if all(k in low for k in group) and not any(a in low for a in avoid):
                return f
    return None


def named_pictures(prompt: str) -> int:
    """Highest <Picture N> the prompt names (0 when none)."""
    return max([int(n) for n in re.findall(r"<\s*Picture\s+(\d+)\s*>", prompt or "", flags=re.I)] or [0])


def pictures_to_use(mode: str, prompt: str, connected: int, choice: str = PICS_AUTO) -> int:
    """How many pictures (image_1..image_K) go to the model.

    by mode + prompt: K = the larger of the mode's minimum (T2I 0, Edit 1, Swap 2) and the highest <Picture N>
    the prompt names - so one workflow with every picture plugged in works for all three modes: Text to image
    ignores the pictures unless the prompt names them, Edit uses picture 1 (+ any it names), Swap uses 1 and 2."""
    if choice == PICS_NONE:
        return 0
    if choice == PICS_ALL:
        return connected
    return min(connected, max(MODE_MIN_PICTURES.get(mode, 0), named_pictures(prompt)))


# --------------------------------------------------------------------------- #
# Sizes
# --------------------------------------------------------------------------- #

def snap(v: float) -> int:
    return max(MULTIPLE, int(round(v / MULTIPLE)) * MULTIPLE)


def ratio_size(rw: int, rh: int, megapixels: float) -> tuple[int, int]:
    """Same maths as ComfyUI's ResolutionSelector (megapixels x 1024 x 1024, rounded to 32): 16 MP 1:1 = 4096."""
    scale = math.sqrt(megapixels * 1024 * 1024 / (rw * rh))
    return snap(rw * scale), snap(rh * scale)


def parse_ratio(text: str) -> tuple[int, int] | None:
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*$", str(text or ""))
    if not m:
        return None
    a, b = float(m.group(1)), float(m.group(2))
    if a <= 0 or b <= 0 or not (1 / 8 <= a / b <= 8):
        return None
    return a, b


def fit_size(w: int, h: int, megapixels: float) -> tuple[int, int]:
    """Grid size (multiples of 32) for picture 1 at ~megapixels that keeps the photo's aspect as exactly as the grid
    allows. Searched within +-12 % of the area first; the window widens (25 %, 40 %) only when the shape would be
    off by more than 0.5 % (small sizes have a coarse grid). No crop is ever needed afterwards."""
    target, r = megapixels * 1024 * 1024, w / h
    best = None
    for window in (0.12, 0.25, 0.40):
        for cw in range(MULTIPLE, 16384 + 1, MULTIPLE):
            ch = snap(cw / r)
            if ch > 16384:
                continue
            dev = cw * ch / target - 1
            if abs(dev) > window:
                continue
            key = (round(abs((cw / ch) / r - 1), 4), abs(dev))
            if best is None or key < best[0]:
                best = (key, cw, ch)
        if best is not None and best[0][0] <= 0.005:
            break
    if best is None:                                    # extreme targets: plain snap
        s = math.sqrt(target / (w * h))
        return snap(w * s), snap(h * s)
    return best[1], best[2]


def scale_total_pixels(image: torch.Tensor, megapixels: float) -> torch.Tensor:
    """Picture 1 for Edit / Swap at ~megapixels on the 32 px grid, WHOLE picture kept: resized (not cropped) to the
    grid size closest to its aspect. (The official 'scale to multiple' crops the edges - a visible zoom - so this
    pack resizes instead; the shape changes by well under 1 % in practice.)"""
    h, w = int(image.shape[1]), int(image.shape[2])
    nw, nh = fit_size(w, h, megapixels)
    if (nw, nh) == (w, h):
        return image[..., :3]
    method = "area" if nw * nh < w * h else "lanczos"
    return comfy.utils.common_upscale(image[..., :3].movedim(-1, 1), nw, nh, method, "disabled").movedim(1, -1)


MAX_SIDE = 16384                   # ComfyUI's MAX_RESOLUTION


def canvas(mode: str, aspect: str, megapixels: float, custom_w: int, custom_h: int, picture_1: torch.Tensor | None,
           enhancer_ratio: str | None) -> tuple[int, int, str]:
    """-> (width, height, why), every side <= 16384 (shape kept, the reason says so when it had to shrink)."""
    w, h, why = _canvas(mode, aspect, megapixels, custom_w, custom_h, picture_1, enhancer_ratio)
    if max(w, h) > MAX_SIDE:
        s = MAX_SIDE / max(w, h)
        w, h = min(MAX_SIDE, (int(w * s) // MULTIPLE) * MULTIPLE), min(MAX_SIDE, (int(h * s) // MULTIPLE) * MULTIPLE)
        why += f"; shrunk to fit ComfyUI's {MAX_SIDE} px limit"
    return max(MULTIPLE, w), max(MULTIPLE, h), why


def _canvas(mode: str, aspect: str, megapixels: float, custom_w: int, custom_h: int, picture_1: torch.Tensor | None,
            enhancer_ratio: str | None) -> tuple[int, int, str]:
    """picture_1 is already scaled (scale_total_pixels) for edit / swap."""
    if picture_1 is not None and mode != MODE_T2I:   # Edit / Swap ALWAYS keep the photo's shape (a different canvas
        why = f"picture 1's shape at {megapixels:g} MP"   # makes the model zoom / crop the picture)
        if aspect != ASPECT_AUTO:
            why += f" - '{aspect}' ignored: {mode} keeps picture 1's aspect"
        return int(picture_1.shape[2]), int(picture_1.shape[1]), why
    if aspect == ASPECT_CUSTOM:
        return snap(custom_w), snap(custom_h), "custom size"
    if aspect in RATIOS:
        return (*ratio_size(*RATIOS[aspect], megapixels), f"{aspect} at {megapixels:g} MP")
    # auto
    if picture_1 is not None and mode != MODE_T2I:
        return int(picture_1.shape[2]), int(picture_1.shape[1]), f"picture 1's shape at {megapixels:g} MP"
    r = parse_ratio(enhancer_ratio) if enhancer_ratio else None
    if r:
        return (*ratio_size(*r, megapixels), f"{enhancer_ratio} chosen by the prompt enhancer, {megapixels:g} MP")
    if picture_1 is not None:
        return (*ratio_size(int(picture_1.shape[2]), int(picture_1.shape[1]), megapixels),
                f"picture 1's shape at {megapixels:g} MP")
    return (*ratio_size(1, 1, megapixels), f"1:1 at {megapixels:g} MP (auto, no enhancer ratio)")


# --------------------------------------------------------------------------- #
# Prompt enhancer (official MiniMax H3 Image PE templates)
# --------------------------------------------------------------------------- #

def read_prompt(name: str) -> str:
    with open(os.path.join(PROMPTS, name), encoding="utf-8") as f:
        return f.read()


STYLE_DETAILED = "Detailed sections"
STYLE_OFFICIAL = "Official MiniMax"
WRITER_STYLES = [STYLE_DETAILED, STYLE_OFFICIAL]


def uses_detailed(mode: str, style: str, custom: str = "") -> bool:
    """The detailed writer is a Text-to-image template; edits keep the official edit template."""
    return mode == MODE_T2I and style == STYLE_DETAILED and not (custom and custom.strip())


def uses_swap(mode: str, custom: str = "") -> bool:
    """Character swap gets its own short-instruction writer (the swap LoRA's training format)."""
    return mode == MODE_SWAP and not (custom and custom.strip())


def task_template(mode: str, custom: str = "", style: str = STYLE_OFFICIAL) -> str:
    if custom and custom.strip():
        return custom
    if uses_swap(mode):
        return read_prompt("swap_task.txt")
    if uses_detailed(mode, style):
        return read_prompt("t2i_detailed_task.txt")
    return read_prompt("t2i_task.txt" if mode == MODE_T2I else "edit_task.txt")


def system_prompt_for(mode: str, style: str, custom: str = "") -> str:
    if uses_swap(mode, custom):
        return read_prompt("swap_system_prompt.txt")
    return read_prompt("detailed_system_prompt.txt" if uses_detailed(mode, style, custom) else "system_prompt.txt")


_RATIO_LINE = re.compile(r"^\s*\**\s*aspect[ _-]?ratio\s*\**\s*[:=]\s*\**\s*(\d+(?:\.\d+)?\s*[:x/]\s*\d+(?:\.\d+)?)\s*\**\s*$",
                         re.I | re.M)


def parse_plain(text: str) -> tuple[str, str]:
    """Detailed writer answer: the prompt as plain text + a line 'ASPECT_RATIO: W:H'. Fences / a leading label
    are removed; the section line breaks are kept (MiniMax-H3-Image reads them well)."""
    t = (text or "").strip()
    t = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", t).strip()
    ratio = ""
    m = None
    for m in _RATIO_LINE.finditer(t):
        pass
    if m:
        ratio = re.sub(r"\s+", "", m.group(1)).replace("x", ":").replace("/", ":")
        t = (t[:m.start()] + t[m.end():]).strip()
    t = re.sub(r"^(final prompt|prompt|output)\s*:\s*", "", t, flags=re.I).strip()
    return (t, ratio) if len(t.split()) >= 8 else ("", "")


def fill_template(template: str, user_prompt: str) -> str:
    """Like the workflows' StringReplace: '{input text}' -> the user's prompt. Without the marker, appended."""
    if "{input text}" in template:
        return template.replace("{input text}", user_prompt)
    return template.rstrip() + "\n\nUser input: " + user_prompt + "\noutput_text:"


def split_thinking(text: str) -> tuple[str, str]:
    reasoning, sep, answer = text.partition("</think>")
    if not sep:
        return "", text.strip()
    return reasoning.replace("<think>", "", 1).strip(), answer.strip()


def parse_answer(text: str) -> tuple[str, str]:
    """-> (expanded_caption, aspect_ratio) from the first JSON object that has a caption (like JsonExtractString,
    also inside ``` fences). Empty strings when nothing usable is found."""
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text or ""):
        try:
            data, _ = decoder.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and data.get("expanded_caption"):
            ratio = data.get("aspect_ratio") or data.get("target_aspect_ratio") or ""
            return str(data["expanded_caption"]).strip(), str(ratio).strip()
    return "", ""


def image_key(images: list[torch.Tensor]) -> str:
    h = hashlib.sha1()
    for im in images:
        h.update(str(tuple(im.shape)).encode())
        h.update(im[:, ::max(1, im.shape[1] // 64), ::max(1, im.shape[2] // 64), :].float().cpu().numpy().tobytes())
    return h.hexdigest()


def vision_copy(image: torch.Tensor, pixels: int = 1024 * 1024) -> torch.Tensor:
    """The LLM reads pictures at about 1 MP (fast; Qwen downsizes anyway)."""
    h, w = int(image.shape[1]), int(image.shape[2])
    s = min(1.0, math.sqrt(pixels / (w * h)))
    if s >= 1.0:
        return image[:1, :, :, :3]
    nw, nh = max(32, round(w * s)), max(32, round(h * s))
    return comfy.utils.common_upscale(image[:1, :, :, :3].movedim(-1, 1), nw, nh, "area", "disabled").movedim(1, -1)


_PE_CACHE: dict[str, tuple[str, str, str]] = {}


def run_enhancer(pe_clip_loader, user_prompt: str, mode: str, images: list[torch.Tensor], settings: dict,
                 node_id=None, report: list | None = None) -> tuple[str, str, str]:
    """-> (caption, aspect_ratio, raw_answer). pe_clip_loader() returns the LLM CLIP (loaded only on a cache miss).
    Cached by everything that changes the answer, so a new image seed never re-runs the LLM."""
    report = report if report is not None else []
    style = settings.get("style", STYLE_OFFICIAL)
    custom = settings.get("custom_task_prompt", "")
    template = task_template(mode, custom, style)
    system = settings.get("system_prompt") or system_prompt_for(mode, style, custom)
    text = fill_template(template, user_prompt)
    key = hashlib.sha1(json.dumps([text, system, mode, image_key(images), settings.get("pe_name"),
                                   {k: v for k, v in settings.items() if k not in ("custom_task_prompt",
                                                                                   "system_prompt")}],
                                  sort_keys=True, default=str).encode("utf-8")).hexdigest()
    if key in _PE_CACHE:
        report.append("  prompt enhancer: same inputs as last time - cached answer reused (LLM not run)")
        return _PE_CACHE[key]
    if settings.get("free_vram", True):            # an LLM sharing VRAM with the 20 GB image model runs 3-10x slower
        try:
            import comfy.model_management as mm
            mm.free_memory(1e30, mm.get_torch_device())
            mm.soft_empty_cache()
            report.append("  prompt enhancer: VRAM freed for the LLM (the image models reload at the next render)")
        except Exception:
            pass
    clip = pe_clip_loader()
    pics = [vision_copy(im) for im in images]
    tokens = clip.tokenize(text, images=pics, skip_template=False, min_length=1,
                           thinking=bool(settings.get("thinking", False)), system_prompt=system)
    sampling = dict(do_sample=True, max_length=int(settings.get("max_tokens", 2048)),
                    temperature=float(settings.get("temperature", 1.0)), top_k=int(settings.get("top_k", 20)),
                    top_p=float(settings.get("top_p", 0.95)), min_p=0.0, repetition_penalty=1.0,
                    presence_penalty=0.0, seed=int(settings.get("seed", 0)), mtp=True)
    try:
        from comfy_extras.nodes_textgen import _generate_text      # streams the text to the node like Generate Text
        raw = _generate_text(clip, tokens, node_id, **sampling)
    except ImportError:
        raw = clip.decode(clip.generate(tokens, **sampling))
    _, answer = split_thinking(raw)
    caption, ratio = parse_answer(answer)
    if not caption:
        caption, ratio = parse_answer(raw)
    if not caption and uses_detailed(mode, style, custom):      # detailed writer answers in plain text
        caption, ratio = parse_plain(answer)
    if not caption and uses_swap(mode, custom):                 # swap writer: one short instruction paragraph
        caption, _ = parse_plain(answer)
        caption = " ".join(caption.replace('"', " ").split()) if caption else ""
        ratio = ""
    if not caption:
        thinking_open = "<think>" in raw and "</think>" not in raw
        if thinking_open or (settings.get("thinking") and not answer.strip()):
            report.append(f"  prompt enhancer: the LLM used all {sampling['max_length']} tokens while THINKING and never "
                          "wrote the prompt - use the Fast setting (Thinking off) or raise Max Tokens")
    result = (caption, ratio, answer)
    if caption:
        _PE_CACHE.clear()                     # keep one answer: enough for 'only the seed changed'
        _PE_CACHE[key] = result
    return result
