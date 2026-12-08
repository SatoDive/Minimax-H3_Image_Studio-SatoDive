<h1 align="center">H3 Image Studio - SatoDive</h1>

<p align="center">
  <b>MiniMax-H3 Image generation, editing, and character swapping in ComfyUI.</b><br>
  Native 16 MP images at any aspect ratio, streamlined into one modular Studio workflow.
</p>

<p align="center">
  <img alt="Model" src="https://img.shields.io/badge/model-MiniMax--H3_Image-f96854">
  <a href="https://www.youtube.com/@SatoDive"><img alt="YouTube" src="https://img.shields.io/badge/YouTube-SatoDive-red"></a>
  <a href="https://www.patreon.com/SatoDive/posts/minimax-h3-image-177624526"><img alt="Patreon" src="https://img.shields.io/badge/Patreon-SatoDive-f96854"></a>
</p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=q5zVHgV_n9c">
    <img src="https://img.youtube.com/vi/q5zVHgV_n9c/maxresdefault.jpg" alt="Watch the Tutorial on YouTube" width="85%">
  </a>
  <br>
  <i>▶️ Click the preview above to watch the full tutorial and breakdown on YouTube</i>
</p>

Generate crisp 16-megapixel images from text, edit existing photos with natural instructions, or swap characters and outfits using a single unified Studio pipeline. Built to run smoothly even on 12GB VRAM GPUs (like the RTX 3060) using INT8, W4A8, or GGUF quantizations.

## Features

- **3 Unified Studio Modes (`Text -> Image`, `Edit`, `Character Swap`)**: Switch seamlessly between pure text generation, base-model photo editing, and LoRA-powered character/outfit swapping inside one workflow.
- **Multi-Reference Pictures Node (`H3 Image Pictures`)**: Load up to 16 reference images with per-image role tagging (`Auto`, `Main`, `Object`, `Style`, `Face`) and automatic or custom sizing.
- **Prompt Studio & Built-In Enhancer (`H3 Image Prompt Studio`)**: One-click prompt chips (`No text`, `Neutral color`, `Front view`, `Match light`, `Keep the rest`, `Don't carry over`), smart `Send Pictures` routing, and an integrated Qwen VL Prompt Enhancer (supporting both *Detailed* and *Official PE* modes).
- **Native 16 MP Sampler (`H3 Image Sampler`)**: Target `1 MP`, `4 MP`, `16 MP`, or `24 MP` across any aspect ratio (`1:1`, `16:9`, `9:16`, `21:9`, etc.), with one-click presets (`Official - euler 6`, `Beta - lcm 6`, `Fast - lcm 4`).
- **Built-In Comparison Output (`H3 Image Output`)**: Inspect your generations immediately using `Result`, split-slider `Compare`, and `Side by Side` tabs, with automatic output saving and a final prompt readout.

## Install

1. Clone or copy the `ComfyUI-H3-Image-Studio-SatoDive` folder into `ComfyUI/custom_nodes/`.
2. Restart ComfyUI.
3. Load the workflow from `workflows/` or grab the ready-to-use workflow (with all sample prompts & model links inside the notes) for free from the video description or [Patreon](https://www.patreon.com/SatoDive/posts/minimax-h3-image-177624526).

**Requirements:** A recent ComfyUI build with native MiniMax-H3 Image support, plus the following models (all download links are documented inside the workflow notes):
- **Diffusion Model:** MiniMax-H3 Image (`INT8` 21 GB, `W4A8` 12 GB, or `GGUF` down to 8 GB)
- **CLIP / Text Encoder:** `Qwen3-VL 32B` (MiniMax text encoder)
- **VAE:** `Minimax_h3_image_vae_fp16`
- **LoRA (for Swap mode only):** `Akatz Character Swap LoRA v1` (`Minimax-H3_image_character_swap_v1`)
- **Prompt Writer LLM (Optional):** Any local Qwen VL model (e.g., `Qwen3.5 9B` or `Qwen3-VL 4B`)

## Workflows

| File | What it does |
|---|---|
| `H3_Image_Studio.json` | **H3 Image Pictures** -> **H3 Image Prompt Studio** -> **H3 Image Sampler** -> **H3 Image Output**. Handles Text-to-Image, Editing, and Character Swap in one graph. |

> 📥 **Free Workflow & Prompts:** All test prompts and model download links are included directly in the sticky notes inside the workflow, also available on [Patreon](https://www.patreon.com/SatoDive/posts/minimax-h3-image-177624526).

## Limits (honest list)

- **Distilled `CFG 1.0` Architecture:** MiniMax-H3 Image is distilled for fast 6-step sampling at `CFG 1.0` (`euler` / `lcm`, `simple` scheduler). Pushing CFG high behaves differently than standard SDXL/Flux models.
- **Character Swap Needs the Swap LoRA:** Pure photo editing (hair, clothes, objects) works natively with the base model, but full identity and outfit swapping requires the Character Swap LoRA enabled in Swap mode.
- **Prompt Enhancer Uses Extra Memory:** The built-in `Prompt Writer LLM` loads a local Qwen VL model to rewrite prompts. If you are tight on system RAM/VRAM, you can bypass it and write prompts directly.
- **High-Megapixel Speed on low vram GPUs:** While the 21 GB `INT8` model runs cleanly on low VRAM Gpu (such as an RTX 3060), generating at `16 MP` or `24 MP` takes more time. Use `1 MP` or `4 MP` for fast drafts before rendering your final high-res image.

## Support & credits

Made by **SatoDive**: [YouTube](https://www.youtube.com/@SatoDive) · [Patreon](https://www.patreon.com/cw/SatoDive) · [Civitai](https://civitai.com/user/SatoDive)
