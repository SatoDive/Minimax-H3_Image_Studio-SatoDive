"""Logic + end-to-end tests on CPU with a tiny real-code H3 Image model and stand-in encoders.

    COMFYUI_PATH=<ComfyUI> python_embeded/python.exe tests/test_studio.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiny_h3img as T  # noqa: E402  (sys.path + CPU args first)

import torch  # noqa: E402
import folder_paths  # noqa: E402
from PIL import Image  # noqa: E402

PKG = os.path.basename(T.PACK)
import importlib  # noqa: E402
pack = importlib.import_module(PKG)
E = importlib.import_module(PKG + ".h3img.engine")
N = importlib.import_module(PKG + ".h3img.nodes")

FAILS = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


class Hidden:
    unique_id = None
    prompt = {"1": {"class_type": "test"}}
    extra_pnginfo = None


class R:
    """What the old single node returned: result = (image, final_prompt, source, report); ui = Output ui."""
    def __init__(self, result, ui):
        self.result, self.ui = result, ui


STUDIO_KEYS = {"pictures", "prompt_enhancer", "enhancer_llm", "enhancer_clip", "pe_max_tokens", "pe_temperature",
               "pe_top_k", "pe_top_p", "pe_thinking", "pe_seed", "custom_enhancer_prompt", "writer_style",
               "free_vram_for_llm"}
OUTPUT_KEYS = {"save_image", "filename_prefix"}


def run(env, mode, prompt, pics=(), picture_files="", images=None, **kw):
    """Pictures -> Prompt Studio -> Sampler -> Output, like the shipped workflow."""
    for c in (N.H3ImagePictures, N.H3ImagePromptStudio, N.H3ImageSampler, N.H3ImageOutput):
        c.hidden = Hidden()
    socks = dict(images or {})
    for i, p in enumerate(pics):
        socks[f"image_{i + 1}"] = p
    pset, _ = N.H3ImagePictures.execute(picture_files=picture_files, images=socks or None,
                                        picture_sizes=kw.pop("picture_sizes", "")).result
    st = dict(pictures=E.PICS_AUTO, prompt_enhancer=False, enhancer_llm="None", pe_max_tokens=8192,
              pe_temperature=1.0, pe_top_k=20, pe_top_p=0.95, pe_thinking=True, pe_seed=0, custom_enhancer_prompt="",
              writer_style=E.STYLE_OFFICIAL)
    sa = dict(aspect_ratio="auto", megapixels=0.25, width=256, height=256, seed=3, steps=2, cfg=1.0,
              sampler_name="euler", scheduler="simple")
    ou = dict(save_image=False, filename_prefix="H3ImageTest/t")
    for k, v in kw.items():
        (st if k in STUDIO_KEYS else ou if k in OUTPUT_KEYS else sa)[k] = v
    bundle, final = N.H3ImagePromptStudio.execute(mode=mode, prompt=prompt, pictures_in=pset, **st).result
    image, source, info = N.H3ImageSampler.execute(model=env["model"], clip=env["clip"], vae=env["vae"],
                                                   prompt=bundle, **sa).result
    out = N.H3ImageOutput.execute(image=image, source=source, info=info, **ou)
    return R((image, final, source, info["report"]), out.ui)


def test_fit_size():
    for (w, h) in [(400, 300), (864, 1152), (1920, 1080), (1000, 1500), (3024, 4032), (1234, 777)]:
        for mp in (1.0, 4.0, 16.0):
            fw, fh = E.fit_size(w, h, mp)
            err = abs((fw / fh) / (w / h) - 1)
            area = fw * fh / (mp * 1048576) - 1
            check(fw % 32 == 0 and fh % 32 == 0 and err < 0.01 and abs(area) <= 0.12,
                  f"picture 1 {w}x{h} at {mp:g} MP -> {fw}x{fh} (shape off {err * 100:.2f} %, area {area * 100:+.1f} %)")
    img = torch.rand(1, 300, 400, 3)
    out = E.scale_total_pixels(img, 0.25)
    check(abs((out.shape[2] / out.shape[1]) / (4 / 3) - 1) < 0.01, "picture 1 resized whole (no crop / zoom)")


def test_sizes():
    check(E.ratio_size(1, 1, 16) == (4096, 4096), "16 MP 1:1 = 4096x4096 (ResolutionSelector maths)")
    check(E.ratio_size(16, 9, 16) == (5472, 3072), "16 MP 16:9 = 5472x3072 (official table)")
    check(E.ratio_size(21, 9, 16) == (6272, 2688), "16 MP 21:9 = 6272x2688 (official table)")
    img = torch.rand(1, 1000, 750, 3)
    s = E.scale_total_pixels(img, 1.0)
    check(s.shape[1] % 32 == 0 and s.shape[2] % 32 == 0 and abs(s.shape[1] * s.shape[2] / 1048576 - 1) < 0.08,
          f"picture scaled to 1 MP on the 32 grid: {s.shape[2]}x{s.shape[1]}")
    w, h, _ = E.canvas(E.MODE_T2I, "auto", 4, 0, 0, None, "3:2")
    check((w, h) == E.ratio_size(3, 2, 4), "T2I auto uses the enhancer ratio")
    w, h, _ = E.canvas(E.MODE_T2I, "auto", 4, 0, 0, None, "nonsense")
    check(w == h, "T2I auto with a bad ratio falls back to 1:1")
    w, h, _ = E.canvas(E.MODE_EDIT, "auto", 4, 0, 0, s, "16:9")
    check((w, h) == (s.shape[2], s.shape[1]), "Edit auto = picture 1's size (enhancer ratio ignored)")
    check(E.canvas(E.MODE_T2I, E.ASPECT_CUSTOM, 4, 1000, 700, None, None)[:2] == (992, 704), "custom snaps to 32")
    for asp in ("16:9", "1:1", E.ASPECT_CUSTOM):
        w, h, why = E.canvas(E.MODE_EDIT, asp, 4, 1000, 700, s, "21:9")
        check((w, h) == (s.shape[2], s.shape[1]) and "ignored" in why, f"Edit keeps picture 1's aspect even with '{asp}'")
    w, h, _ = E.canvas(E.MODE_SWAP, "16:9", 4, 0, 0, s, None)
    check((w, h) == (s.shape[2], s.shape[1]), "Swap keeps picture 1's aspect too")
    w, h, _ = E.canvas(E.MODE_T2I, "1:1", 100, 0, 0, None, None)
    check((w, h) == (10240, 10240), f"100 MP 1:1 = {w}x{h}")
    w, h, why = E.canvas(E.MODE_T2I, "21:9", 100, 0, 0, None, None)
    check(w <= 16384 and abs(w * h / 1048576 - 100) < 1 and "shrunk" not in why, f"100 MP 21:9 = {w}x{h}, fits")
    long_pic = torch.zeros(1, 32, 8 * 32, 3)
    w, h, why = E.canvas(E.MODE_T2I, "auto", 100, 0, 0, long_pic, None)
    check(w <= 16384 and h <= 16384 and w % 32 == 0 and "shrunk" in why and abs(w / h - 8) < 0.2,
          f"8:1 at 100 MP clamped to {w}x{h}, shape kept, reported")


def test_pictures_logic():
    P = E.pictures_to_use
    check(P(E.MODE_T2I, "a fox", 2) == 0, "T2I ignores connected pictures by default")
    check(P(E.MODE_T2I, "a fox like <Picture 2>", 2) == 2, "T2I uses pictures the prompt names")
    check(P(E.MODE_EDIT, "make it blue", 2) == 1, "Edit uses picture 1 only (the character picture stays out)")
    check(P(E.MODE_EDIT, "put <Picture 3>'s hat on <Picture 1>", 3) == 3, "Edit adds pictures the prompt names")
    check(P(E.MODE_SWAP, "swap", 3) == 2, "Swap uses pictures 1 + 2")
    check(P(E.MODE_EDIT, "x", 3, E.PICS_ALL) == 3 and P(E.MODE_SWAP, "x", 3, E.PICS_NONE) == 0, "all / none")
    check(P(E.MODE_EDIT, "<Picture 9>", 2) == 2, "never more than connected")
    check(E.parse_picture_files("a.png\n\n# c\n b.png ") == ["a.png", "b.png"], "picture_files parsed")
    check(E.merge_pictures(["f1", "f2"], {"image_2": "s2"}) == ["f1", "s2"], "socket image_2 replaces file 2")
    check(E.merge_pictures(["f1"], {"image_3": "s3"}) == ["f1", "s3"], "gaps closed, order kept")


def test_ref_sizes():
    R = E.ref_size
    check(R(864, 1152, "auto", 4096, 4096) == (1024, 1376), "auto = official short edge 1024 (small picture)")
    check(R(3000, 4000, "auto", 4096, 4096) == (2048, 2720), "auto = official short edge capped at 2048")
    w, h = R(864, 1152, "match", 2048, 2048)
    check(abs(w * h - 2048 * 2048) / (2048 * 2048) < 0.03 and w % 32 == 0, f"match = output area: {w}x{h}")
    w2, h2 = R(864, 1152, "x2", 2048, 2048)
    check(abs(w2 * h2 - 2 * 2048 * 2048) / (2 * 2048 * 2048) < 0.03, f"x2 = twice the output area: {w2}x{h2}")
    check(R(864, 1152, "max", 4096, 4096) == (864, 1152), "max = the picture's own size")
    w, h = R(864, 1152, "x2", 6000, 6000)
    check(max(w, h) <= 8192, f"every side stays <= 8192 (MiniMax API limit): {w}x{h}")
    w, h = R(4000, 100, "max", 512, 512)
    check(min(w, h) >= 128, f"every side stays >= 128: {w}x{h}")
    check(E.parse_picture_sizes("match\nbogus\n", 4) == ["match", "auto", "auto", "auto"], "picture_sizes parsed")


DETAILED_ANSWER = "A quiet winter photograph in landscape format.\n\n[Setting]\nA small snowy station with pine slopes behind it and a red roof.\n\n[Color and Image Quality]\nSnow white and pine green. The image contains no text, letters or numbers.\n\nASPECT_RATIO: 3:2"


def test_detailed_writer():
    cap, r = E.parse_plain(DETAILED_ANSWER)
    check(r == "3:2" and cap.startswith("A quiet winter") and "[Setting]" in cap and "ASPECT_RATIO" not in cap
          and "\n[Setting]\n" in cap, "detailed answer: sections + line breaks kept, ratio read, ratio line removed")
    cap, r = E.parse_plain("```" + "\n" + DETAILED_ANSWER.replace("ASPECT_RATIO: 3:2", "**Aspect ratio:** 4:5") + "\n```")
    check(r == "4:5" and not cap.startswith("```"), "fenced answer + bold 'Aspect ratio:' line handled")
    check(E.parse_plain("ok") == ("", ""), "too-short answer rejected")
    t = E.task_template(E.MODE_T2I, "", E.STYLE_DETAILED)
    check("[Foreground Subject" in t and "{input text}" in t and "ASPECT_RATIO" in t, "detailed T2I template used")
    check(E.task_template(E.MODE_EDIT, "", E.STYLE_DETAILED) == E.read_prompt("edit_task.txt"),
          "edits keep the official edit template")
    check("ASPECT_RATIO" in E.system_prompt_for(E.MODE_T2I, E.STYLE_DETAILED)
          and "JSON" in E.system_prompt_for(E.MODE_T2I, E.STYLE_OFFICIAL), "system prompt follows the style")
    low = t.lower()
    check(not any(w in low for w in ("oyster", "brittany", "pier", "mustard")),
          "the user's sample prompt (harbor / oyster) never leaks into the shipped template")


SWAP_ANSWER = ("Replace the woman with long brown hair in the striped shirt in <Picture 1> with the character from "
               "<Picture 2>. Keep her position, pose, and expression. Preserve the background and everyone else in the "
               "scene. Carry over the reference character's costume and materials, and match the light in the source shot.")


def test_swap_writer():
    t = E.task_template(E.MODE_SWAP, "", E.STYLE_DETAILED)
    check("CHARACTER SWAP LoRA" in t and "{input text}" in t and "Replace the <target> in <Picture 1>" in t,
          "Swap uses the swap LoRA instruction template (not the long edit rewriter)")
    check("<Subject" not in t.split("## Rules")[0] and "Subject N" in t, "swap template forbids <Subject N> captions")
    check("instruction" in E.system_prompt_for(E.MODE_SWAP, E.STYLE_DETAILED), "swap system prompt")
    check(E.task_template(E.MODE_EDIT, "", E.STYLE_DETAILED) == E.read_prompt("edit_task.txt"), "Edit keeps the official edit template")
    check(E.task_template(E.MODE_SWAP, "my own {input text}") == "my own {input text}", "a custom prompt still wins in Swap")
    low = t.lower()
    check(not any(w in low for w in ("blue-skinned", "forest", "core room", "golden sun")),
          "the user's screenshot scene never leaks into the swap template")


def test_parse():
    cap, r = E.parse_answer('```json\n{"expanded_caption":"A \\"red\\" fox.","aspect_ratio":"4:5"}\n```')
    check((cap, r) == ('A "red" fox.', "4:5"), "JSON answer parsed in a code fence with escaped quotes")
    cap, r = E.parse_answer('{"expanded_caption":"x","target_aspect_ratio":"7:3"}')
    check(r == "7:3", "edit template key target_aspect_ratio read")
    check(E.parse_answer("no json here") == ("", ""), "no JSON -> empty")
    think, ans = E.split_thinking("<think>abc</think> {}")
    check(think == "abc" and ans == "{}", "thinking split")
    t2i, ed = E.task_template(E.MODE_T2I), E.task_template(E.MODE_EDIT)
    check("{input text}" in t2i and "{input text}" in ed and "aspect_ratio" in t2i, "official templates shipped")
    check(E.fill_template(t2i, "a fox").count("a fox") == 1 and "{input text}" not in E.fill_template(t2i, "a fox"),
          "template filled like StringReplace")
    clips = ["Qwen3.5_9b_qwen_image_2.1_pe_i2i.safetensors", "Qwen3.5_9b_w4a8_gptq_(for_Minimax_Image).safetensors"]
    check(E.pick(clips, ("qwen3.5", "9b", "minimax"), ("qwen3.5", "9b"), avoid=("qwen_image",)) == clips[1],
          "auto-pick the MiniMax PE LLM")


def test_lazy():
    L = N.H3ImageSampler.check_lazy_status
    check(L(prompt={"mode": E.MODE_T2I}, swap_model=None) == [], "Sampler, T2I: swap_model is not run")
    check(L(prompt={"mode": E.MODE_SWAP}, swap_model=None) == ["swap_model"], "Sampler, Swap: asks for swap_model")
    check(L(prompt={"mode": E.MODE_SWAP}) == [], "unconnected swap_model is never requested")
    P = N.H3ImagePromptStudio.check_lazy_status
    check(P(prompt_enhancer=False, enhancer_clip=None) == [], "Prompt Studio, enhancer off: LLM not loaded")
    check(P(prompt_enhancer=True, enhancer_clip=None) == ["enhancer_clip"], "enhancer on: asks for the LLM")
    check(P(prompt_enhancer=True) == [], "unconnected enhancer_clip is never requested")


def test_end_to_end():
    out_dir = tempfile.mkdtemp(prefix="h3img_out_")
    in_dir = tempfile.mkdtemp(prefix="h3img_in_")
    folder_paths.set_output_directory(out_dir)
    folder_paths.set_temp_directory(out_dir)
    folder_paths.set_input_directory(in_dir)
    Image.new("RGB", (400, 300), (200, 30, 30)).save(os.path.join(in_dir, "scene.png"))
    Image.new("RGB", (200, 200), (30, 30, 200)).save(os.path.join(in_dir, "char.png"))
    clip, vae = T.FakeClip(), T.FakeImageVAE()
    base = T.build_model()
    env = {"model": base, "clip": clip, "vae": vae}

    r = run(env, E.MODE_T2I, "a red fox", aspect_ratio="3:2", megapixels=0.25)
    img = r.result[0]
    check(tuple(img.shape[1:3]) == (416, 640) and torch.isfinite(img).all(),
          f"T2I 3:2 0.25 MP renders {img.shape[2]}x{img.shape[1]}")
    check(clip.calls[-1]["text"] == "a red fox" and clip.calls[-1]["pictures"] == [], "T2I prompt sent as written")
    res = (r.ui or {}).get("h3img_result", [{}])[0]
    check("images" in r.ui and res.get("width") == 640 and res.get("source") is None, "panel result payload")

    files = "scene.png\nchar.png"
    r = run(env, E.MODE_T2I, "a fox", picture_files=files, aspect_ratio="1:1")
    check(clip.calls[-1]["pictures"] == [], "one workflow: T2I with both pictures loaded sends none")
    r = run(env, E.MODE_EDIT, "make it night", picture_files=files, aspect_ratio="16:9", megapixels=0.25)
    src_h, src_w = r.result[2].shape[1:3]
    check(tuple(r.result[0].shape[1:3]) == (src_h, src_w) and abs((src_w / src_h) / (400 / 300) - 1) < 0.01,
          f"Edit render keeps the photo's aspect with the Sampler on 16:9: {r.result[0].shape[2]}x{r.result[0].shape[1]}")
    r = run(env, E.MODE_EDIT, "make <Picture 1> blue", picture_files=files)
    check(len(clip.calls[-1]["pictures"]) == 1 and tuple(r.result[0].shape[1:3]) == tuple(r.result[2].shape[1:3]),
          "Edit from picture_files: picture 1 only, canvas = picture 1's shape")
    check(r.ui["h3img_result"][0]["source"] is not None, "panel gets picture 1 for the compare view")
    sock = torch.rand(1, 128, 128, 3)
    run(env, E.MODE_SWAP, "Swap <Picture 1> with <Picture 2>", picture_files=files, images={"image_2": sock})
    check(len(clip.calls[-1]["pictures"]) == 2, "Swap: file 1 + socket image_2")

    swap_calls = []
    swap = T.build_model(seed=1)
    r = run(env, E.MODE_SWAP, "Swap the human in <Picture 1> with <Picture 2>", picture_files=files,
            swap_model=swap)
    check("swap_model (character swap LoRA)" in r.result[3], "Swap renders with swap_model")
    r = run(env, E.MODE_SWAP, "Swap <Picture 1> <Picture 2>", picture_files=files, swap_model=base)
    check("LoRA node bypassed" in r.result[3], "bypassed swap LoRA node (swap_model is model) is reported")
    r = run(env, E.MODE_SWAP, "Swap <Picture 1> <Picture 2>", picture_files=files)
    check("WARNING: Character swap without 'swap_model'" in r.result[3], "swap without swap_model is reported")
    try:
        run(env, E.MODE_SWAP, "swap", picture_files="scene.png")
        check(False, "swap with one picture refused")
    except ValueError:
        check(True, "swap with one picture refused")
    try:
        run(env, E.MODE_EDIT, "x", picture_files="missing.png")
        check(False, "missing picture file refused")
    except ValueError as e:
        check("upload it again" in str(e), "missing picture file refused with a clear message")

    a = run(env, E.MODE_T2I, "a fox", aspect_ratio="1:1", seed=5).result[0]
    b = run(env, E.MODE_T2I, "a fox", aspect_ratio="1:1", seed=5).result[0]
    c = run(env, E.MODE_T2I, "a fox", aspect_ratio="1:1", seed=6).result[0]
    check(torch.equal(a, b) and not torch.equal(a, c), "same seed = same image, new seed = new image")

    # prompt enhancer on a socket LLM, and on the enhancer_llm picker (native Load CLIP code)
    llm = T.FakeLLM()
    r = run(env, E.MODE_T2I, "a fox", prompt_enhancer=True, enhancer_clip=llm, seed=1)
    check(r.result[1] == "A detailed caption about <Picture 1>.", "enhanced caption is the final prompt")
    check(clip.calls[-1]["text"] == r.result[1], "the H3 encoder receives the enhanced caption")
    check(tuple(r.result[0].shape[1:3]) == (416, 640), "T2I auto follows the enhancer's 3:2")
    sent = llm.calls[-1]
    check("input_text: a fox" in sent["text"] and sent.get("thinking") is True and
          sent["sampling"]["top_k"] == 20 and sent["sampling"]["max_length"] == 8192,
          "Thorough: official T2I template + official sampling (top_k 20, 8192 tokens, thinking)")
    n = len(llm.calls)
    run(env, E.MODE_T2I, "a fox", prompt_enhancer=True, enhancer_clip=llm, seed=2)
    check(len(llm.calls) == n, "new image seed reuses the cached enhancer answer (LLM not run)")
    import comfy.model_management as mm
    freed, orig_free = [], mm.free_memory
    mm.free_memory = lambda *a, **k: (freed.append(a), orig_free(*a, **k))[1]
    try:
        llm5 = T.FakeLLM()
        r = run(env, E.MODE_T2I, "a quick fox", prompt_enhancer=True, enhancer_clip=llm5, seed=4, pe_thinking=False,
                pe_max_tokens=2048)
        fast = llm5.calls[-1]
        check(fast.get("thinking") is False and fast["sampling"]["max_length"] == 2048, "Fast: no thinking, 2048 tokens")
        check(len(freed) >= 1 and "VRAM freed for the LLM" in r.result[3], "VRAM is freed before the LLM runs")
        r = run(env, E.MODE_T2I, "a slow fox", prompt_enhancer=True, enhancer_clip=T.FakeLLM(), seed=5,
                free_vram_for_llm=False)
        check("VRAM freed for the LLM" not in r.result[3], "free_vram_for_llm OFF: nothing is unloaded before the LLM")
    finally:
        mm.free_memory = orig_free
    stuck = T.FakeLLM(answer="<think>" + "hmm " * 50)
    r = run(env, E.MODE_T2I, "a stuck fox", prompt_enhancer=True, enhancer_clip=stuck, seed=6)
    check("tokens while THINKING" in r.result[3] and r.result[1] == "a stuck fox",
          "thinking that runs out of tokens is explained (your prompt is used)")
    llm2, loads = T.FakeLLM(), []
    orig = N.nodes.CLIPLoader.load_clip
    N.nodes.CLIPLoader.load_clip = lambda self, name, type="", device="": (loads.append((name, type)) or (llm2,))
    try:
        run(env, E.MODE_EDIT, "make it blue", picture_files=files, prompt_enhancer=True, enhancer_llm="pe.safetensors")
        check(loads == [("pe.safetensors", "minimax")], "enhancer_llm loaded with Load CLIP code, type minimax")
        check("User input: make it blue" in llm2.calls[-1]["text"] and len(llm2.calls[-1].get("images", [])) == 1,
              "Edit enhancer: official edit template + picture 1")
        run(env, E.MODE_T2I, "a dog", prompt_enhancer=False, enhancer_llm="pe.safetensors")
        check(len(loads) == 1, "enhancer OFF: the LLM is not loaded")
    finally:
        N.nodes.CLIPLoader.load_clip = orig
    r = run(env, E.MODE_T2I, "a cat", prompt_enhancer=True)
    check(r.result[1] == "a cat" and "no LLM" in r.result[3], "enhancer ON with no LLM -> your prompt, reported")
    check(r.ui["h3img_result"][0]["final_prompt"] == "a cat" and "canvas:" in r.ui["h3img_result"][0]["report"],
          "Output gets the final prompt + full report from the Sampler")
    llm.answer = "sorry, no json"
    r = run(env, E.MODE_T2I, "a cow", prompt_enhancer=True, enhancer_clip=llm)
    check(r.result[1] == "a cow" and "your prompt is used" in r.result[3], "bad LLM answer -> user prompt")

    def boom(*a, **k):
        raise RuntimeError("LLM exploded")
    llm.generate = boom
    r = run(env, E.MODE_T2I, "a dog", prompt_enhancer=True, enhancer_clip=llm)
    check(r.result[1] == "a dog" and "FAILED" in r.result[3], "LLM crash -> user prompt, render continues")

    # the panel's Enhance job: prompt writer node, LLM only, result for review
    W = N.H3ImagePromptWriter
    W.hidden = Hidden()
    pset, first = N.H3ImagePictures.execute(picture_files=files, images=None).result
    check(len(pset["images"]) == 2 and pset["names"] == ["scene.png", "char.png"] and first.shape[2] == 400,
          "Pictures node: files in order, picture_1 output")
    llm3 = T.FakeLLM()
    out = W.execute(mode=E.MODE_EDIT, prompt="make it blue", picture_files=files, pictures=E.PICS_AUTO,
                    enhancer_llm="None", pe_max_tokens=8192, pe_temperature=1.0, pe_top_k=20, pe_top_p=0.95,
                    pe_thinking=True, pe_seed=0, custom_enhancer_prompt="", clip=llm3)
    rv = out.ui["h3img_writer"][0]
    check(rv["ok"] and rv["after"].startswith("A detailed caption") and rv["before"] == "make it blue"
          and rv["aspect_ratio"] == "3:2", "prompt writer returns before / after / ratio for review")
    check(len(llm3.calls[-1].get("images", [])) == 1 and "User input: make it blue" in llm3.calls[-1]["text"],
          "prompt writer: official edit template + picture 1")
    out = W.execute(mode=E.MODE_T2I, prompt="a fox", picture_files="", pictures=E.PICS_AUTO, enhancer_llm="None",
                    pe_max_tokens=8192, pe_temperature=1.0, pe_top_k=20, pe_top_p=0.95, pe_thinking=True, pe_seed=0,
                    custom_enhancer_prompt="", clip=None)
    check(not out.ui["h3img_writer"][0]["ok"] and "no LLM" in out.ui["h3img_writer"][0]["report"],
          "prompt writer with no LLM says so (nothing applied)")

    # per-picture sizes reach the VAE references; all-auto keeps ComfyUI's own conditioning node
    n0 = len(vae.encodes)
    r = run(env, E.MODE_SWAP, "Swap <Picture 1> with <Picture 2>", picture_files=files, picture_sizes="max\nmatch",
            megapixels=0.25)
    enc = vae.encodes[n0:]
    check(len(enc) == 2 and tuple(enc[1][1:3]) != tuple(enc[0][1:3]) and "picture sizes: <Picture 1> max" in r.result[3],
          f"per-picture sizes used: {[e[1:3] for e in enc]}")
    r = run(env, E.MODE_SWAP, "Swap <Picture 1> with <Picture 2>", picture_files=files, megapixels=0.25)
    check("picture sizes: auto (official)" in r.result[3], "all auto -> official conditioning path")

    # detailed writer end to end: plain-text answer -> multi-line final prompt + its ratio drives the canvas
    llm4 = T.FakeLLM(answer="<think>plan</think>" + DETAILED_ANSWER)
    r = run(env, E.MODE_T2I, "old man selling tea at a station", prompt_enhancer=True, enhancer_clip=llm4,
            writer_style=E.STYLE_DETAILED, aspect_ratio="auto")
    check(r.result[1].startswith("A quiet winter") and "[Setting]" in r.result[1] and clip.calls[-1]["text"] == r.result[1]
          and r.result[0].shape[2] > r.result[0].shape[1], "detailed prompt reaches H3; its 3:2 ratio shapes the canvas")
    check("User idea: old man selling tea at a station" in llm4.calls[-1]["text"]
          and "ASPECT_RATIO" in llm4.calls[-1].get("system_prompt", ""), "LLM got the detailed template + system prompt")

    # Swap Enhance -> one short instruction in the LoRA's format reaches H3 (both pictures shown to the LLM)
    llm6 = T.FakeLLM(answer='<think>x</think>"' + SWAP_ANSWER + '"')
    r = run(env, E.MODE_SWAP, "swap the girl with my character", picture_files=files, prompt_enhancer=True,
            enhancer_clip=llm6, megapixels=0.25)
    check(r.result[1] == SWAP_ANSWER and clip.calls[-1]["text"] == SWAP_ANSWER and len(r.result[1].split()) < 90,
          "Swap Enhance gives the short LoRA instruction (quotes stripped, no long caption)")
    sent = llm6.calls[-1]
    check("User request: swap the girl with my character" in sent["text"] and len(sent.get("images", [])) == 2,
          "swap writer sees the request + both pictures")

    run(env, E.MODE_T2I, "saved", save_image=True)
    check(any("H3ImageTest" in os.path.join(d, f) for d, _, fs in os.walk(out_dir) for f in fs), "image saved")


if __name__ == "__main__":
    test_fit_size()
    test_sizes()
    test_pictures_logic()
    test_ref_sizes()
    test_detailed_writer()
    test_swap_writer()
    test_parse()
    test_lazy()
    test_end_to_end()
    print(f"\n{'ALL PASS' if not FAILS else str(len(FAILS)) + ' FAIL'}")
    sys.exit(1 if FAILS else 0)
