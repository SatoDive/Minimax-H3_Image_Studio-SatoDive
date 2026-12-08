# H3 Image Studio - SatoDive

**MiniMax H3 Image** in ComfyUI: text to image, picture editing (up to 16 pictures) and character swap, with **4
SatoDive nodes** next to **ComfyUI's native loaders**. One workflow covers all three modes: you switch the mode in
the Prompt Studio and nothing is rewired. Every node has a studio panel in the SatoDive look (the same dark cards,
segments and switches as the H3 Ashmo pack).

## The workflow

`workflows/H3_Image_Studio.json`: 5 native loaders and 4 SatoDive nodes.

| Node | Role |
| --- | --- |
| Load Diffusion Model | `minimax_h3_image_pruned_int8_convrot` |
| Load CLIP | `qwen3vl_32b_minimax_h3` (type **minimax**), the image model's text encoder |
| Load VAE | `minimax_h3_image_vae_fp16` |
| LoraLoaderModelOnly | the character swap LoRA, feeding the Sampler's `swap_model`. ComfyUI runs it **only in Character Swap mode** |
| Load CLIP (Prompt Writer LLM) | the **separate AI text encoder** (`qwen3.5_9b_w4a8_gptq`, type minimax), feeding the Prompt Studio's `enhancer_clip`. It is only run when you press ✨ Enhance or turn on *Enhance at every render* |
| **H3 Image Pictures** | up to 16 pictures, in `<Picture N>` order: upload, drop or pick, then reorder and remove. Tiles show each picture's role in the current mode; dimmed tiles are not sent. Each tile has a **Size** menu: *Auto* (official), *Match* (the output's area), *x2* (twice the output's area) or *Max* (the picture's own size) |
| **H3 Image Prompt Studio** | **mode switch** (Text → Image · Edit · Character Swap), prompt, `<Picture N>` chips, **Fixes** chips, **Edit starter**, **✨ Enhance prompt** with review, an **Original / Enhanced** switch and **prompt history** (your own prompt is never lost), *Send pictures*, and the Prompt Writer LLM settings |
| **H3 Image Sampler** | resolution (live size badge, megapixels 0.25 to 100, aspect ratios, custom size, *Final at 16 MP · same seed*), sampler presets, steps, CFG, sampler, scheduler, seed, and a **Preview** that shows the live sampling frames and then **keeps the last image**. Does the conditioning, sampling and decode with ComfyUI's own code |
| **H3 Image Output** | result, **Compare** slider (picture 1 ↔ result), side by side, live preview, progress bar, save switch, file prefix, final prompt (with *Use as my prompt*) and run report |

`workflows/examples/` holds the same graph preset to the three official Comfy-Org templates: Text to image (16 MP,
enhancer on), Edit (16 MP, enhancer on) and Character swap (1 MP, enhancer off).

**How one workflow serves every mode.** The Prompt Studio picks the pictures for the mode: none in Text → Image,
picture 1 in Edit, pictures 1 and 2 in Swap, plus any picture the prompt names. Its `enhancer_clip` input and the
Sampler's `swap_model` input are *lazy*: ComfyUI evaluates what feeds them only when needed. So Text → Image never
loads the swap LoRA or the LLM.

**✨ Enhance prompt** runs only the Prompt Writer LLM, as a separate small job (no image), with the official
MiniMax enhancer prompt for the mode. The result appears in a review box: editable, with your original beside it
and the ratio the LLM chose. **Apply** replaces your prompt and, by default, turns *Enhance at every render* off.
Nothing runs by itself.

**Panels stay consistent:**
- Every setting is a real node widget, so it is saved in the workflow and survives tab switches and reloads.
- The panels read each other through the graph links (badges, roles and sizes follow the linked nodes).
- Every listener belongs to its node and is removed when the node goes away (tab switch, delete).
- Resizing a node grows its big box: the prompt box, the picture strip, the previews. Pictures always fit inside
  their box (scaled to fit); they never push the other controls down or out of the node.
- The Sampler and Output panels show the previews themselves, so ComfyUI's own preview under those nodes is hidden.

## Install

1. Delete any older `ComfyUI-H3-Image-Studio-SatoDive` folder first (1.x and 2.x nodes are gone), unzip into
   `ComfyUI/custom_nodes/`, then restart ComfyUI.
2. You need ComfyUI with native MiniMax H3 Image support (`MiniMaxH3ImageConditioning`; tested on 0.47.3). No
   extra Python packages are needed.
3. Open `workflows/H3_Image_Studio.json`.

### Models

| Folder | File |
| --- | --- |
| `diffusion_models` | [minimax_h3_image_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/resolve/main/diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors) (21 GB) |
| `text_encoders` | [qwen3vl_32b_minimax_h3](https://huggingface.co/Comfy-Org/MiniMax-H3/tree/main/text_encoders) (int8 or nvfp4) |
| `vae` | [minimax_h3_image_vae_fp16](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/resolve/main/vae/minimax_h3_image_vae_fp16.safetensors) |
| `text_encoders` (Prompt Writer LLM) | [qwen3.5_9b_w4a8_gptq](https://huggingface.co/Comfy-Org/Qwen3.5/resolve/main/text_encoders/qwen3.5_9b_w4a8_gptq.safetensors) |
| `loras` | [h3_image_character_swap_v1](https://huggingface.co/akatz-ai/MiniMax-H3-Image-Character-Swap-LoRA/resolve/main/h3_image_character_swap_v1.safetensors) (155 MB, by Akatz) |

**About the swap LoRA:** ComfyUI checks every loader's file before a run, even a node used only in Swap mode.
Until you have the LoRA, **bypass the LoRA node (Ctrl+B)** to use Text → Image and Edit. If you then render in
Swap mode, the Studio says in its report that no swap LoRA is in use. Your `minimax_h3_character_swap_*` files are
the **video** swap LoRAs, not this one.

## What users found (and what the pack does with it)

Sources: [MiniMax prompt-writing skill (official)](https://github.com/MiniMax-AI/MiniMax-H3-Image/blob/main/skills/h3-image-prompt-writing/SKILL.md),
[MiniMax-H3-Image repo](https://github.com/MiniMax-AI/MiniMax-H3-Image),
[community ComfyUI prompt guide (vyrekai)](https://huggingface.co/vyrekai/minimax-h3-image-comfyui-workflows/blob/main/MINIMAX_H3_IMAGE_PROMPT_GUIDE.md),
[OpenArt guide](https://openart.ai/blog/minimax-h3-image-prompt-guide/),
[pixlstash PR #2770](https://github.com/Pikselkroken/pixlstash/pull/2770),
[Wan2GP #2265](https://github.com/deepbeepmeep/Wan2GP/issues/2265).

| Finding | In the pack |
| --- | --- |
| 6 steps, CFG 1, euler + simple. More steps add nothing. No negative prompt: at CFG 1 it is zeroed. | Defaults, the *Official* preset, and the "CFG 1 · no negative" badge |
| `lcm` at 6 steps gives the most realistic skin; lcm at 4 steps still works | *Skin · lcm 6* and *Fast · lcm 4* presets (Sampler) |
| Best at about 16 MP, works 4 to 20 MP, sides multiples of 32. Below 2 MP faces and hands break; at 4 MP distant faces break. | Size notes; everything snapped to 32 |
| Draft at 4 MP, then the final at 16 MP with the same seed | *Final at 16 MP · same seed* button |
| Name pictures `<Picture N>` in input order; give each picture one job; only send pictures that add something | `<Picture N>` chips, picture roles on tiles, *By mode + prompt* sending |
| No text: write "The image contains no text, letters or numbers." | *No text* fix |
| Colour cast: "neutral white balance"; too many people: exact count; pasted-in look: match light and shadows; reference leaks backdrop or pose: say "do not carry over" | *Fixes* chips |
| Edits: describe the result, keep-lists, "everything else in <Picture 1> stays exactly the same", one change per round, restart from the original to avoid drift | *Edit starter*, *Keep the rest* |
| Write prose: task before style, layout before details, concrete visible words, no keyword spam ("8k, masterpiece"). Typical length 120 to 350 words, 400 to 900 with many references. | Prompt box hint; the official enhancer prompt does this for you |
| Enhancer: the official edit template enhances short instructions; the community says turn it off when you wrote a full keep-list prompt | Enhancer OFF by default, ✨ Enhance on demand with review |

The official model accepts 655,360 to 20,000,000 px at ratios 1:3 to 3:1. This pack allows up to 100 MP (on
request) and marks anything above 20 MP as experimental.

## Tests

```
python_embeded\python.exe tests\test_studio.py          # sizes, picture choice, lazy inputs, enhancer, prompt writer, end-to-end renders
python_embeded\python.exe tests\validate_workflows.py   # every shipped workflow: widget layout, wiring, validate_prompt
python_embeded\python.exe tools\make_workflows.py       # regenerate the workflows from the live node definitions
python tools\build_web.py                                # rebuild web/h3_image_studio.js from tools/ashmo_base.js + tools/panel_src.js
```

The tests run on CPU with a tiny, randomly initialised H3 Image model built from ComfyUI's own classes, plus
stand-in encoders and a stand-in LLM. They never touch the GPU or your models.

## Changelog

### 3.2.3 (2026-12-06)
- **Fix: ✨ Enhance in Character Swap wrote a long, wrong prompt.** Swap was routed through MiniMax's general edit
  rewriter, which writes long "<Subject 1> … partially preserved" captions. The swap LoRA was trained on short,
  direct instructions. Swap now has its own writer, in the LoRA author's format: "Replace the <who> in
  <Picture 1> with the character from <Picture 2>. Keep her position, pose, and expression. Preserve the
  background and everyone else in the scene. Carry over the reference character's costume and materials, and
  match the light in the source shot." It is 40-90 words, and the LLM looks at the pictures to name who to
  replace. In Swap mode the starter button writes the same format. Edit is unchanged.

### 3.2.2 (2026-12-06)
- **✨ Enhance is much faster.** It had taken 8+ minutes with a 4B LLM, for three reasons:
  - *Thinking* was ON with 8192 max tokens, and the LLM wrote ~7400 tokens.
  - The LLM shared VRAM with the 20 GB H3 Image model still loaded from the last render, so it ran at 7.6
    instead of ~24 tokens/s.
  - Edit / Swap use the long official edit prompt.
- What changed:
  - New **Speed** switch: **Fast** (default: Thinking off, 2048 tokens; about 30 s - 1 min) or **Thorough**
    (official: Thinking on, 8192 tokens; minutes).
  - The image models now leave the GPU before the LLM writes (*free_vram_for_llm*, ON by default; they reload
    at the next render).
  - The Enhance status shows live tokens, tok/s and elapsed time.
  - When Thinking uses up all tokens, the report says so. Workflows saved before 3.2.2 keep their old values:
    click **Fast** once.

### 3.2.1 (2026-12-06)
- **Edit and Swap keep your photo's aspect, with the whole picture.** Two causes of zoomed-in edits are fixed:
  - The Sampler's aspect ratio (for example a 3:2 left over from a Text → Image Enhance) was applied to edits too.
    The model then filled the different shape by zooming and cropping. Now Edit / Swap always use picture 1's shape;
    the ratio and custom size apply to Text → Image only. The panel greys them out and says so.
  - The official "scale to multiple of 32" step cropped the picture's edges (up to ~6 % of a side). Picture 1 is
    now resized, not cropped, to the 32 px grid size closest to its exact shape (typically 0-0.5 % off). The panel
    badge shows the same size before you render.

### 3.2.0 (2026-12-06)
- **New Text → Image writer style: "Detailed sections"** (the default; *Official MiniMax* stays one click away in
  the Prompt Writer LLM card). The LLM writes a long, art-directed prompt:
  - an opening paragraph: kind of image, format, medium or camera, place, time and light;
  - then labelled sections, picked for the idea, such as [Setting] / [Weather and Space],
    [Foreground Subject: …], [Midground], [Background], [Props and Details], [Text and Layout],
    [Lens and Composition], [Lighting] and [Color and Image Quality].
- It is written in the language of the medium you asked for: camera, lens and film grain for photos; line and
  colour for anime; paper and brushwork for watercolor; materials and render look for 3D; exact quoted text and
  layout for posters.
- It keeps every fact you gave, uses exact counts and camera-relative positions, says which hand does what,
  avoids keyword spam, and adds the official no-text sentence when you asked for no text. Typical length is
  250-450 words, because MiniMax-H3-Image follows long detailed prompts best. It also picks the aspect ratio.
- Edit and Swap keep the official MiniMax edit prompt, because it describes changes to your pictures. The
  shipped Text → Image example keeps *Official MiniMax*, so it still reproduces the official workflow.

### 3.1.0 (2026-12-06)
- **Your original prompt is never lost.** After you Apply an enhanced prompt, the Prompt Studio shows an
  **Original (yours) / Enhanced** switch. One click goes back to your own words and another goes forward to the
  enhanced version, and edits to each version are kept. **Prompt history** lists earlier pairs (last 15) with
  *Use original* / *Use enhanced*. Everything is saved in the workflow.
- **Per-picture size** (Pictures node, a Size menu on each tile):
  - *Auto*: the official MiniMax H3 Image size, a short edge of 1024-2048 px. All-Auto runs ComfyUI's own
    conditioning node, identical to the official workflows.
  - *Match*: the output's area.
  - *x2*: twice the output's area.
  - *Max*: the picture's own size.
  - Why this is supported: the model packs each reference picture with its own position grid, so other sizes are
    valid, and every choice stays inside MiniMax's 128-8192 px limit. The run report lists the size used for each
    picture. In Edit / Swap, picture 1 is first scaled to the output's megapixels (official chain).

### 3.0.3 (2026-12-06)
- **Typed settings no longer reset.** Megapixels, width, height, steps, CFG, seed, the file prefix, the LLM
  settings and your own enhancer prompt used to be stored only on Enter or when you left the field. After you
  minimised ComfyUI, ran ✨ Enhance or queued a render straight after typing, the node kept the old value and the
  panel later showed it again (and that old value was rendered). Now every keystroke is stored, the value is
  cleaned up (clamped / rounded) when you leave the field, and ComfyUI's change tracker is told at once, so saves,
  tab switches and undo see it too.

### 3.0.2 (2026-12-06)
- **Side by Side and Compare work for every run.** They use the picture 1 the run sent, or else picture 1 from the
  linked Pictures node. A Text → Image run says plainly that there is nothing to compare. While sampling, the live
  frame shows inside the chosen view.
- **✨ Enhance prompt can no longer get stuck.** It used to stay dead after a force stop, and when pressed twice
  with the same inputs (ComfyUI's cache sent no answer). It now ends on the answer, an error, a stop, a cached
  run, or a job cleared from the queue. While a job runs, the button becomes **✕ Cancel enhance**. Every click
  re-runs the small writer node, while the LLM answer itself stays cached, so a repeat is instant.

### 3.0.1 (2026-12-06)
- Result and preview pictures stay **inside** their node. They are scaled to fit the space the node gives them and
  grow or shrink when you resize the node; other controls are never pushed down.
- The Sampler has a **Preview** card: live sampling frames, then the final image, which stays (also after tab
  switches). ComfyUI's own preview under the Sampler is gone.

### 3.0.0 (2026-12-06)
- **4 SatoDive nodes instead of one all-in-one node** (as asked): Pictures, Prompt Studio, Sampler and Output, each
  with its own Ashmo-style panel. The native loaders stay native. **Breaking**: 2.x workflows need the new workflow.
- Panels stay right across tab switches, reloads and resizes. Listeners are owned per node and removed on removal
  (tested: 7 tab round trips, 0 leaked listeners, every value and node size kept). Big boxes grow with the node.
- The Sampler's megapixel buttons sit on their own row; segment labels never wrap.

### 2.0.0 (2026-12-06)
- **One node, one workflow, every mode.** The Studio takes the native loaders' `model`, `clip` and `vae`. The swap
  LoRA (LoraLoaderModelOnly) arrives on the lazy `swap_model` input, used only in Swap. The H3 Image Loader node and
  the pipe are removed (**breaking**: 1.x workflows need the new workflow).
- **Separate Prompt Writer text encoder** (its own Load CLIP on the lazy `enhancer_clip` input) and the
  **✨ Enhance prompt** button: only the LLM runs, you review the result, then Apply. New node
  *H3 Image Prompt Writer - SatoDive* (used by the button, also usable alone).
- Pictures live in the Studio: upload, drop, pick, reorder, roles, and *By mode + prompt* sending.
- New studio panel in the SatoDive Ashmo look: live size badge, Compare slider, live preview, progress, run report.
- Research findings built in: fix chips, edit starter, sampler presets, draft → final, size notes.

### 1.0.1 (2026-12-06)
- `megapixels` up to 100 MP; custom width and height up to 16384; canvas kept within ComfyUI's 16384 px limit.

### 1.0.0 (2026-12-06)
- First version: H3 Image Loader + H3 Image Studio and three example workflows.
