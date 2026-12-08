"""H3 Image Studio - SatoDive: MiniMax H3 Image (text to image, edit, character swap) in 4 nodes + native loaders.

    Load Diffusion Model / Load CLIP / Load VAE / LoraLoaderModelOnly (swap LoRA) / Load CLIP (prompt-writer LLM)
                                    - ComfyUI's native loaders -
    H3 Image Pictures      - SatoDive   up to 16 pictures (<Picture 1>...) from ComfyUI/input or image sockets
    H3 Image Prompt Studio - SatoDive   mode switch, prompt, picture choice, ✨ Enhance (separate LLM, reviewed)
    H3 Image Sampler       - SatoDive   size, sampling: conditioning + sampler + decode (swap LoRA in Swap mode)
    H3 Image Output        - SatoDive   result, before / after compare, save, final prompt, report

Two lazy inputs keep one workflow right for every mode: ComfyUI runs what feeds them only when needed -
`enhancer_clip` (Prompt Studio, the LLM, only with 'Enhance at every render') and `swap_model` (Sampler, only in
Character swap). Everything else is ComfyUI's own code (MiniMaxH3ImageConditioning, samplers, VAE decode,
Generate Text's path), so results match the official Comfy-Org workflows for the same settings.
"""

from __future__ import annotations

import time

import torch

import comfy.model_management as mm
import comfy.samplers
import folder_paths
import nodes
from comfy_api.latest import io

from . import engine as E

CATEGORY = "H3 Image Studio - SatoDive"
LOG = "[H3 Image Studio - SatoDive]"
NONE = "None"
PICS = io.Custom("H3_IMAGE_PICTURES")
PROMPT = io.Custom("H3_IMAGE_PROMPT")
INFO = io.Custom("H3_IMAGE_INFO")


def log(title: str, lines: list) -> str:
    text = "\n".join(str(x) for x in lines)
    print(f"{LOG} {title}\n{text}")
    return text


def _files(folder: str) -> list[str]:
    try:
        return folder_paths.get_filename_list(folder)
    except Exception:
        return []


def _node_id(cls):
    return str(cls.hidden.unique_id) if cls.hidden and cls.hidden.unique_id is not None else None


def load_pictures(picture_files, images) -> tuple[list[torch.Tensor], list[str]]:
    """picture_files (one input-folder file per line) + image_N sockets -> pictures in <Picture N> order + names."""
    files = E.parse_picture_files(picture_files)
    loaded, names = [], {}
    for name in files:
        if not folder_paths.exists_annotated_filepath(name):
            raise ValueError(f"{LOG} picture '{name}' is not in ComfyUI/input - upload it again in the Pictures panel.")
        loaded.append(nodes.LoadImage().load_image(name)[0][:1])
    socks = {k: v for k, v in (images or {}).items() if v is not None}
    tagged = E.merge_pictures(list(zip(loaded, files)), {k: (v, k + " socket") for k, v in socks.items()})
    return [t[0][:1] for t in tagged], [t[1] for t in tagged]


def enhance(enhancer_clip, enhancer_llm, prompt, mode, pics, node_id, report, settings):
    """Prompt enhancer (official MiniMax PE prompts) on a socket LLM or the enhancer_llm file. Never raises."""
    own = enhancer_clip is None
    if own and enhancer_llm in (None, "", NONE):
        report.append("  prompt enhancer: no LLM (connect the Prompt Writer LLM to 'enhancer_clip' or pick "
                      "'enhancer_llm') - your prompt is used")
        return prompt, None
    ran, held = [], []
    settings["pe_name"] = enhancer_llm if own else f"clip@{id(enhancer_clip)}"   # another LLM = another cache key

    def loader():
        ran.append(True)
        if not own:
            return enhancer_clip
        report.append(f"  prompt enhancer: loading {enhancer_llm}")
        held.append(nodes.CLIPLoader().load_clip(enhancer_llm, "minimax", "default")[0])
        return held[0]
    t = time.time()
    try:
        caption, ratio, raw = E.run_enhancer(loader, prompt, mode, pics, settings, node_id, report)
    except mm.InterruptProcessingException:
        raise
    except Exception as error:                       # never stop the render for the enhancer
        report.append(f"  prompt enhancer FAILED ({type(error).__name__}: {error}) - your prompt is used")
        return prompt, None
    finally:
        if ran:                                      # LLM out of VRAM (and RAM when we loaded it) before H3 runs
            held.clear()
            mm.free_memory(1e30, mm.get_torch_device())
            mm.cleanup_models_gc()
            mm.soft_empty_cache()
    if not caption:
        report.append("  prompt enhancer: no expanded_caption in the answer - your prompt is used. Answer start: "
                      + raw[:200].replace("\n", " "))
        return prompt, None
    report.append(f"  prompt enhancer: {len(caption.split())} words, ratio {ratio or '-'}"
                  + (f", LLM {time.time() - t:.1f} s" if ran else " (cached)"))
    return caption, ratio


def condition(clip, vae, prompt_text, w, h, pics, sizes, report):
    """MiniMax H3 Image conditioning. All pictures 'auto' -> ComfyUI's own MiniMaxH3ImageConditioning, untouched
    (identical to the official workflows). Otherwise the same steps with each picture's VAE reference at its chosen
    size (the Qwen copy stays at the official 1024 px short edge)."""
    import comfy.model_management
    import node_helpers
    from comfy_extras import nodes_minimax_h3 as M
    if all(z == E.REF_AUTO for z in sizes):
        refs = {f"image_{i + 1}": p for i, p in enumerate(pics)} or None
        out = M.MiniMaxH3ImageConditioning.execute(clip=clip, prompt=prompt_text, width=w, height=h, vae=vae,
                                                   images=refs)
        if pics:
            report.append("  picture sizes: auto (official)")
        return out.result[0], out.result[1]
    vision, refs, used = [], [], []
    for i, (p, z) in enumerate(zip(pics, sizes)):
        pw, ph = int(p.shape[2]), int(p.shape[1])
        vision.append(M._resize_to(p, M._size_short_edge(pw, ph, M.IMAGE_REF_SHORT_EDGE, M.IMAGE_REF_SHORT_EDGE)))
        size = E.ref_size(pw, ph, z, w, h)
        lat = vae.encode(M._resize_to(p, size))
        refs.append({"kind": "image", "latent_h": lat.shape[-2], "latent_w": lat.shape[-1], "latent": lat})
        used.append(f"<Picture {i + 1}> {z} {size[0]}x{size[1]}")
    report.append("  picture sizes: " + ", ".join(used))
    cond = clip.encode_from_tokens_scheduled(clip.tokenize(prompt_text, images=vision, picture_label="Picture %d: "))
    cond = node_helpers.conditioning_set_values(cond, {"minimax_refs": refs})
    latent = torch.zeros([1, 24, 1, h // 16, w // 16], device=comfy.model_management.intermediate_device())
    return cond, {"samples": latent}


def _pe_inputs():
    return [
        io.Int.Input("pe_max_tokens", default=2048, min=256, max=32768, advanced=True,
                     tooltip="Prompt enhancer: max tokens of the answer (thinking included). 2048 is plenty without "
                             "thinking (a detailed prompt is ~600-900 tokens); thinking needs 6000-8192."),
        io.Float.Input("pe_temperature", default=1.0, min=0.01, max=2.0, step=0.01, advanced=True,
                       tooltip="Prompt enhancer temperature (official: 1.0)."),
        io.Int.Input("pe_top_k", default=20, min=0, max=1000, advanced=True),
        io.Float.Input("pe_top_p", default=0.95, min=0.0, max=1.0, step=0.01, advanced=True),
        io.Boolean.Input("pe_thinking", default=False, advanced=True,
                         tooltip="OFF (default, fast): the LLM writes the prompt straight away (~30 s-1 min). ON "
                                 "(official): it reasons first - thousands of extra tokens, several minutes."),
        io.Int.Input("pe_seed", default=0, min=0, max=0xffffffffffffffff, advanced=True,
                     tooltip="Seed of the prompt enhancer. Same prompt + pictures + seed = cached answer."),
        io.String.Input("custom_enhancer_prompt", multiline=True, default="", advanced=True,
                        tooltip="Empty = the official MiniMax H3 Image enhancer prompt of the mode. Your own text "
                                "replaces it; '{input text}' is replaced by your prompt."),
        io.Boolean.Input("free_vram_for_llm", default=True, optional=True, advanced=True,
                         tooltip="ON (default): the image models leave the GPU before the LLM writes (a 4B LLM next to "
                                 "the 20 GB H3 Image model ran ~3x slower). They reload at the next render. OFF: keep "
                                 "everything loaded."),
        io.Combo.Input("writer_style", options=E.WRITER_STYLES, default=E.STYLE_DETAILED, optional=True,
                       tooltip="Text to image only (Edit uses the official edit prompt; Character swap uses the swap LoRA's short instruction).\nDetailed sections "
                               "(default): a long art-directed prompt - opening paragraph + labelled sections "
                               "([Setting], [Foreground Subject], [Lens and Composition], [Color and Image "
                               "Quality]...) in the language of the medium you asked for (photo, anime, watercolor, "
                               "3D, poster...).\nOfficial MiniMax: the official MiniMax H3 Image enhancer prompt."),
    ]


def _pe_settings(kw):
    return dict(max_tokens=kw["pe_max_tokens"], temperature=kw["pe_temperature"], top_k=kw["pe_top_k"],
                top_p=kw["pe_top_p"], thinking=kw["pe_thinking"], seed=kw["pe_seed"],
                custom_task_prompt=kw["custom_enhancer_prompt"], style=kw.get("writer_style", E.STYLE_DETAILED),
                free_vram=kw.get("free_vram_for_llm", True))


# =========================================================================== #
# 1. Pictures
# =========================================================================== #

class H3ImagePictures(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="H3ImagePictures_SatoDive",
            display_name="H3 Image Pictures - SatoDive",
            category=CATEGORY,
            description=("Up to 16 pictures for MiniMax H3 Image, in <Picture N> order: upload / drop / pick from "
                         "ComfyUI/input in the panel, reorder, remove. A connected image_N socket replaces picture N. "
                         "Keep them all loaded - the Prompt Studio sends only what each mode needs."),
            search_aliases=["h3 image pictures", "h3 reference images", "minimax picture"],
            inputs=[
                io.String.Input("picture_files", multiline=True, default="",
                                tooltip="One ComfyUI/input file per line, in <Picture N> order (the panel writes "
                                        "this)."),
                io.Autogrow.Input("images", optional=True, template=io.Autogrow.TemplateNames(
                    io.Image.Input("image", tooltip="Replaces picture N (image_N = <Picture N>)."),
                    names=[f"image_{i}" for i in range(1, E.MAX_REFS + 1)], min=0)),
                io.String.Input("picture_sizes", multiline=True, default="", optional=True,
                                tooltip="Size each picture is given to the model, one per line in picture order "
                                        "(the tiles' Size menu writes this): auto = official (short edge 1024-2048 "
                                        "px), match = the output's area, x2 = twice the output's area, max = the "
                                        "picture's own size. Every side stays within 128-8192 px."),
            ],
            outputs=[PICS.Output(display_name="pictures"),
                     io.Image.Output(display_name="picture_1", tooltip="Picture 1 (black 64x64 when none).")],
        )

    @classmethod
    def execute(cls, picture_files, images=None, picture_sizes="") -> io.NodeOutput:
        pics, names = load_pictures(picture_files, images)
        sizes = E.parse_picture_sizes(picture_sizes, len(pics))
        first = pics[0] if pics else torch.zeros(1, 64, 64, 3)
        info = [{"name": n, "width": int(p.shape[2]), "height": int(p.shape[1]), "size": z}
                for p, n, z in zip(pics, names, sizes)]
        return io.NodeOutput({"images": pics, "names": names, "sizes": sizes}, first, ui={"h3img_pictures": info})


# =========================================================================== #
# 2. Prompt Studio
# =========================================================================== #

class H3ImagePromptStudio(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="H3ImagePromptStudio_SatoDive",
            display_name="H3 Image Prompt Studio - SatoDive",
            category=CATEGORY,
            description=("Mode switch + prompt for MiniMax H3 Image.\n"
                         "• Text to image: pictures are ignored unless the prompt names them (<Picture N>).\n"
                         "• Edit (pictures): <Picture 1> is edited; other pictures join when the prompt names them.\n"
                         "• Character swap: <Picture 1> = the scene, <Picture 2> = the character.\n"
                         "✨ Enhance prompt (panel) rewrites your idea with the separate Prompt Writer LLM - you review "
                         "it before it is used. 'Enhance at every render' does it at each Run (OFF by default)."),
            search_aliases=["h3 image prompt", "minimax prompt studio", "h3 image mode"],
            inputs=[
                io.Combo.Input("mode", options=E.MODES, default=E.MODE_T2I,
                               tooltip="Text to image / Edit (pictures) / Character swap - the whole workflow "
                                       "follows it."),
                io.String.Input("prompt", multiline=True, dynamic_prompts=True, default="",
                                tooltip="What to make or change. Name pictures as <Picture 1>, <Picture 2>..."),
                io.Combo.Input("pictures", options=E.PICTURE_CHOICES, default=E.PICS_AUTO,
                               tooltip="Which pictures reach the model.\nby mode + prompt (default): Text to image "
                                       "none, Edit picture 1, Swap pictures 1 + 2 - plus every picture the prompt "
                                       "names.\nall connected: every picture.\nnone: no picture."),
                io.Boolean.Input("prompt_enhancer", default=False,
                                 tooltip="ON: at every Run the LLM rewrites your prompt first (like the official "
                                         "workflows), unreviewed. OFF (default): your prompt is used as written - use "
                                         "✨ Enhance prompt to rewrite it once and review it."),
                io.Combo.Input("enhancer_llm", options=[NONE] + _files("text_encoders"), default=NONE,
                               tooltip="Only when nothing is connected to 'enhancer_clip': the LLM file to load "
                                       "(Load CLIP code, type minimax), freed after."),
                *_pe_inputs(),
                PICS.Input("pictures_in", optional=True, display_name="picture set",
                           tooltip="From H3 Image Pictures."),
                io.Clip.Input("enhancer_clip", optional=True, lazy=True,
                              tooltip="The separate Prompt Writer LLM: Load CLIP with qwen3.5_9b_w4a8_gptq (type "
                                      "minimax). Lazy: loaded only when 'Enhance at every render' is ON."),
            ],
            outputs=[PROMPT.Output(display_name="prompt"), io.String.Output(display_name="final_prompt")],
            hidden=[io.Hidden.unique_id],
        )

    @classmethod
    def check_lazy_status(cls, **kw) -> list[str]:
        if kw.get("prompt_enhancer") and "enhancer_clip" in kw and kw["enhancer_clip"] is None:
            return ["enhancer_clip"]
        return []

    @classmethod
    def execute(cls, mode, prompt, pictures, prompt_enhancer, enhancer_llm, pictures_in=None, enhancer_clip=None,
                **kw) -> io.NodeOutput:
        if not prompt.strip():
            raise ValueError(f"{LOG} the prompt is empty.")
        connected = list((pictures_in or {}).get("images") or [])
        need = E.MODE_MIN_PICTURES.get(mode, 0)
        if len(connected) < need:
            raise ValueError(f"{LOG} {mode} needs {need} picture(s) in H3 Image Pictures - {len(connected)} given.")
        pics = connected[:E.pictures_to_use(mode, prompt, len(connected), pictures)]
        report = [f"  mode: {mode}", f"  pictures: {len(pics)} of {len(connected)} ({pictures})"]
        final, ratio = prompt, None
        if prompt_enhancer:
            vision = [E.scale_total_pixels(pics[0][..., :3], 1.0)] + pics[1:] if pics and mode != E.MODE_T2I else pics
            final, ratio = enhance(enhancer_clip, enhancer_llm, prompt, mode, vision, _node_id(cls), report,
                                   _pe_settings(kw))
        else:
            report.append("  prompt enhancer: OFF - your prompt is used as written")
        text = log("prompt", report)
        sizes = list((pictures_in or {}).get("sizes") or [])[:len(pics)]
        bundle = {"mode": mode, "prompt": final, "user_prompt": prompt, "ratio": ratio, "pictures": pics,
                  "sizes": sizes + [E.REF_AUTO] * (len(pics) - len(sizes)), "report": text}
        return io.NodeOutput(bundle, final, ui={"h3img_prompt": [{"final_prompt": final, "ratio": ratio or "",
                                                                   "report": text}]})


# =========================================================================== #
# 3. Sampler
# =========================================================================== #

class H3ImageSampler(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="H3ImageSampler_SatoDive",
            display_name="H3 Image Sampler - SatoDive",
            category=CATEGORY,
            description=("Renders MiniMax H3 Image: size, conditioning (ComfyUI's MiniMaxH3ImageConditioning with the "
                         "pictures as references), sampling, decode. In Character swap mode it renders with "
                         "'swap_model' (the model through a LoraLoaderModelOnly with the swap LoRA). 6 steps, CFG 1, "
                         "euler + simple = the distilled checkpoint's settings."),
            search_aliases=["h3 image sampler", "minimax image render", "h3 image ksampler"],
            inputs=[
                io.Model.Input("model", tooltip="Load Diffusion Model: minimax_h3_image_pruned_int8_convrot. Chain "
                                                "LoraLoaderModelOnly nodes here for LoRAs used in every mode."),
                io.Clip.Input("clip", tooltip="Load CLIP: qwen3vl_32b_minimax_h3, type 'minimax'."),
                io.Vae.Input("vae", tooltip="Load VAE: minimax_h3_image_vae_fp16."),
                PROMPT.Input("prompt", tooltip="From H3 Image Prompt Studio."),
                io.Combo.Input("aspect_ratio", options=E.ASPECTS, default=E.ASPECT_AUTO,
                               tooltip="auto: Edit / Swap = picture 1's shape; Text to image = the enhancer's ratio "
                                       "(1:1 without it).\nA ratio: that shape at 'megapixels'.\ncustom: exactly "
                                       "width x height (rounded to 32)."),
                io.Float.Input("megapixels", default=16.0, min=0.25, max=100.0, step=0.25,
                               tooltip="Up to 100 MP. Native ~16 MP; 4-20 MP tested, above 20 MP experimental; below "
                                       "2 MP faces / hands can break. 4 MP is much faster on 12 GB. The swap LoRA was "
                                       "tested at 1 MP. Edit / Swap: picture 1 is scaled to this first."),
                io.Int.Input("width", default=2048, min=64, max=16384, step=32,
                             tooltip="Only with aspect_ratio = custom."),
                io.Int.Input("height", default=2048, min=64, max=16384, step=32,
                             tooltip="Only with aspect_ratio = custom."),
                io.Int.Input("seed", default=0, min=0, max=0xffffffffffffffff, control_after_generate=True),
                io.Int.Input("steps", default=6, min=1, max=100, tooltip="6 = official."),
                io.Float.Input("cfg", default=1.0, min=0.0, max=20.0, step=0.1, round=0.01,
                               tooltip="1.0 = one pass per step (CFG-distilled; the negative is zeroed)."),
                io.Combo.Input("sampler_name", options=comfy.samplers.KSampler.SAMPLERS, default="euler"),
                io.Combo.Input("scheduler", options=comfy.samplers.KSampler.SCHEDULERS, default="simple"),
                io.Model.Input("swap_model", optional=True, lazy=True,
                               tooltip="Character swap only: the model through a LoraLoaderModelOnly with "
                                       "h3_image_character_swap_v1. Lazy: not run in the other modes."),
            ],
            outputs=[io.Image.Output(display_name="image"),
                     io.Image.Output(display_name="source", tooltip="Picture 1 as sent (the result in Text to "
                                                                    "image)."),
                     INFO.Output(display_name="info")],
            hidden=[io.Hidden.unique_id],
        )

    @classmethod
    def check_lazy_status(cls, **kw) -> list[str]:
        bundle = kw.get("prompt") or {}
        if isinstance(bundle, dict) and bundle.get("mode") == E.MODE_SWAP and "swap_model" in kw \
                and kw["swap_model"] is None:
            return ["swap_model"]
        return []

    @classmethod
    def execute(cls, model, clip, vae, prompt, aspect_ratio, megapixels, width, height, seed, steps, cfg,
                sampler_name, scheduler, swap_model=None) -> io.NodeOutput:
        t0 = time.time()
        mode, final_prompt = prompt["mode"], prompt["prompt"]
        pics = list(prompt.get("pictures") or [])
        report = [prompt.get("report", "").rstrip()]
        if pics and mode != E.MODE_T2I:         # picture 1 scaled to the megapixels, like the official resize chain
            pics[0] = E.scale_total_pixels(pics[0][..., :3], float(megapixels))
            report.append(f"  picture 1 sent at {pics[0].shape[2]}x{pics[0].shape[1]}")
        w, h, why = E.canvas(mode, aspect_ratio, float(megapixels), width, height, pics[0] if pics else None,
                             prompt.get("ratio"))
        report.append(f"  canvas: {w}x{h} ({w * h / 1048576:.2f} MP, {why})")
        if mode == E.MODE_SWAP:
            if swap_model is not None and swap_model is model:
                report.append("  WARNING: swap_model is the plain model (LoRA node bypassed?) - no swap LoRA in use")
            elif swap_model is not None:
                model = swap_model
                report.append("  model: swap_model (character swap LoRA)")
            else:
                report.append("  WARNING: Character swap without 'swap_model' (no swap LoRA) - the base model edits "
                              "instead")
        sizes = list(prompt.get("sizes") or [])[:len(pics)]
        sizes += [E.REF_AUTO] * (len(pics) - len(sizes))
        positive, latent = condition(clip, vae, final_prompt, w, h, pics, sizes, report)
        negative = nodes.ConditioningZeroOut().zero_out(positive)[0]
        report.append(f"  sampling: {steps} steps, cfg {cfg:g}, {sampler_name} + {scheduler}, seed {seed}")
        samples = nodes.common_ksampler(model, seed, steps, cfg, sampler_name, scheduler, positive, negative, latent,
                                        denoise=1.0)[0]
        image = nodes.VAEDecode().decode(vae, samples)[0]
        report.append(f"  output: {image.shape[2]}x{image.shape[1]} in {time.time() - t0:.1f} s")
        text = log("render", report)
        info = {"mode": mode, "final_prompt": final_prompt, "seed": int(seed), "seconds": round(time.time() - t0, 1),
                "width": int(image.shape[2]), "height": int(image.shape[1]), "report": text,
                "has_source": bool(pics), "sampler_node": _node_id(cls)}
        return io.NodeOutput(image, pics[0] if pics else image, info,
                             ui={"h3img_render": [{k: v for k, v in info.items() if k != "report"}]})


# =========================================================================== #
# 4. Output
# =========================================================================== #

class H3ImageOutput(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="H3ImageOutput_SatoDive",
            display_name="H3 Image Output - SatoDive",
            category=CATEGORY,
            description=("Shows the result (Result / Compare slider / Side by side), saves it with the workflow inside "
                         "the PNG, and shows the final prompt H3 read and the run report."),
            search_aliases=["h3 image output", "h3 image save", "minimax image preview"],
            is_output_node=True,
            inputs=[
                io.Image.Input("image"),
                io.Boolean.Input("save_image", default=True,
                                 tooltip="ON (default): saved to ComfyUI/output with the workflow inside the PNG. "
                                         "OFF: preview only (temp)."),
                io.String.Input("filename_prefix", default="H3Image/H3Image",
                                tooltip="Folder / name inside ComfyUI/output."),
                io.Image.Input("source", optional=True, tooltip="Picture 1 for the compare view."),
                INFO.Input("info", optional=True, tooltip="From H3 Image Sampler (final prompt, seed, report)."),
            ],
            hidden=[io.Hidden.prompt, io.Hidden.extra_pnginfo],
        )

    @classmethod
    def execute(cls, image, save_image, filename_prefix, source=None, info=None) -> io.NodeOutput:
        saver = nodes.SaveImage() if save_image else nodes.PreviewImage()
        ui = saver.save_images(image, filename_prefix=filename_prefix or "H3Image/H3Image",
                               prompt=cls.hidden.prompt if cls.hidden else None,
                               extra_pnginfo=cls.hidden.extra_pnginfo if cls.hidden else None)["ui"]
        info = dict(info or {})
        src = None
        if source is not None and info.get("has_source", True) and source is not image:
            src = nodes.PreviewImage().save_images(source[:1], filename_prefix="H3Image_source")["ui"]["images"][0]
        ui["h3img_result"] = [{"image": ui["images"][0], "source": src,
                               "width": int(image.shape[2]), "height": int(image.shape[1]),
                               **{k: info.get(k) for k in ("mode", "seed", "seconds", "final_prompt", "report")}}]
        return io.NodeOutput(ui=ui)


# =========================================================================== #
# Prompt Writer (the Prompt Studio's ✨ Enhance job)
# =========================================================================== #

class H3ImagePromptWriter(io.ComfyNode):
    """The panel's '✨ Enhance prompt' job: only the LLM runs (no image), the answer comes back for review."""

    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="H3ImagePromptWriter_SatoDive",
            display_name="H3 Image Prompt Writer - SatoDive",
            category=CATEGORY,
            description=("Rewrites your intention into a MiniMax H3 Image prompt with the official MiniMax enhancer "
                         "prompts (T2I / edit) on a separate LLM text encoder (Qwen3.5 9B on a Load CLIP). The Prompt "
                         "Studio's '✨ Enhance' button runs it on its own - review the result, then Apply."),
            search_aliases=["h3 image prompt enhancer", "minimax prompt writer", "h3 prompt rewrite"],
            is_output_node=True,
            inputs=[
                io.Combo.Input("mode", options=E.MODES, default=E.MODE_T2I),
                io.String.Input("prompt", multiline=True, default=""),
                io.String.Input("picture_files", multiline=True, default="",
                                tooltip="Pictures from ComfyUI/input, one per line (the edit enhancer looks at them)."),
                io.Combo.Input("pictures", options=E.PICTURE_CHOICES, default=E.PICS_AUTO),
                io.Combo.Input("enhancer_llm", options=[NONE] + _files("text_encoders"), default=NONE,
                               tooltip="Used when nothing is connected to 'clip'."),
                *[i for i in _pe_inputs()],
                io.Clip.Input("clip", optional=True, tooltip="Load CLIP with the LLM (type minimax)."),
                io.Int.Input("nonce", optional=True, default=0, min=0, max=0xffffffffffffffff, advanced=True,
                             tooltip="Changed by every ✨ Enhance click so ComfyUI always answers (the LLM answer "
                                     "itself is still cached by prompt + pictures + LLM seed)."),
            ],
            outputs=[io.String.Output(display_name="prompt"), io.String.Output(display_name="aspect_ratio")],
            hidden=[io.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, mode, prompt, picture_files, pictures, enhancer_llm, clip=None, nonce=0, **kw) -> io.NodeOutput:
        if not prompt.strip():
            raise ValueError(f"{LOG} write your idea in the prompt first.")
        report = [f"  mode: {mode}"]
        connected, _ = load_pictures(picture_files, None)
        pics = connected[:E.pictures_to_use(mode, prompt, len(connected), pictures)]
        if pics and mode != E.MODE_T2I:
            pics[0] = E.scale_total_pixels(pics[0][..., :3], 1.0)      # the LLM reads ~1 MP anyway
        report.append(f"  pictures shown to the LLM: {len(pics)}")
        caption, ratio = enhance(clip, enhancer_llm, prompt, mode, pics, _node_id(cls), report, _pe_settings(kw))
        ok = caption != prompt
        text = log("prompt writer", report)
        ui = {"h3img_writer": [{"before": prompt, "after": caption if ok else "", "aspect_ratio": ratio or "",
                                "ok": ok, "report": text}]}
        return io.NodeOutput(caption, ratio or "", ui=ui)


NODES = [H3ImagePictures, H3ImagePromptStudio, H3ImageSampler, H3ImageOutput, H3ImagePromptWriter]
