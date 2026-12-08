"""A tiny, randomly initialised MiniMax H3 Image built with ComfyUI's own model classes (CPU) + stand-in encoders.

Only the widths are shrunk: the packed layout, the <Picture N> reference blocks, RoPE, timesteps, the image model
sampling and the sampler path are the real ComfyUI code. Never touches the GPU or your models folder.
Set COMFYUI_PATH to the ComfyUI folder (default: the ComfyUI next to CLAUDE_CODE_PROJ).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
COMFY = os.environ.get("COMFYUI_PATH") or os.path.abspath(os.path.join(PACK, "..", "..", "..", "ComfyUI"))
for p in (COMFY, os.path.dirname(PACK)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
sys.argv = [sys.argv[0], "--cpu"]
import comfy.options  # noqa: E402
comfy.options.enable_args_parsing()

import torch  # noqa: E402
try:   # GPU hidden: comfy_kitchen's int8 attention probe would query a device
    import comfy_kitchen
    comfy_kitchen.int8_attention_is_available = lambda *a, **k: False
except Exception:
    pass
import comfy.model_patcher  # noqa: E402
import comfy.supported_models  # noqa: E402

TEXT_DIM = 48
HIDDEN = 96
UNET_CONFIG = {
    "image_model": "minimax_h3_image",
    "hidden_size": HIDDEN, "num_layers": 2, "token_refiner_num_layers": 1,
    "num_attention_heads": 2, "attention_head_dim": 48, "ffn_hidden_size": 128,
    "latents_dim": 24, "patch_size": [1, 2, 2], "text_dim": TEXT_DIM,
    "timestep_input_dim": 32, "time_embed_hidden_size": 64, "time_embed_dim": 32,
    "rope_inv_freq_len": 6, "dtype": torch.float32,
    "pdd_sigmas": [1.0, 0.85, 0.7, 0.5, 0.3, 0.15, 0.0],
}


def build_model(seed=0):
    torch.manual_seed(seed)
    cfg = comfy.supported_models.MiniMaxH3Image(UNET_CONFIG)
    cfg.set_inference_dtype(torch.float32, None)
    model = cfg.get_model({})
    dm = model.diffusion_model
    with torch.no_grad():
        for name, p in dm.named_parameters():
            if p.ndim >= 2:
                p.copy_(torch.randn_like(p) * (0.6 / p.shape[1] ** 0.5))
            elif "norm" in name:
                p.fill_(1.0)
            else:
                p.copy_(torch.randn_like(p) * 0.02)
        if hasattr(dm, "rope") and hasattr(dm.rope, "inv_freq"):
            dm.rope.inv_freq.copy_(1.0 / (10000 ** (torch.arange(6, dtype=torch.float32) / 6)))
    return comfy.model_patcher.ModelPatcher(model, load_device=torch.device("cpu"), offload_device=torch.device("cpu"))


class FakeClip:
    """Stand-in for the Qwen3-VL encoder: 4 vision rows per picture (tag 0), one token per character after."""

    def __init__(self):
        self.calls = []

    def tokenize(self, text, images=None, **kw):
        n = len(images or [])
        ids = [(4000 + i, 1.0) for i in range(n) for _ in range(4)] + [(ord(c) % 3000 + 10, 1.0) for c in text]
        self._vision = 4 * n
        self.calls.append({"text": text, "pictures": [tuple(im.shape) for im in (images or [])], **kw})
        return {"qwen3vl_32b": [ids]}

    def encode_from_tokens_scheduled(self, tokens, **kw):
        ids = [t[0] for t in tokens["qwen3vl_32b"][0]]
        states = torch.zeros(1, len(ids), TEXT_DIM)
        acc = torch.zeros(TEXT_DIM)
        for i, t in enumerate(ids):
            acc = 0.9 * acc + torch.randn(TEXT_DIM, generator=torch.Generator().manual_seed(t))
            states[0, i] = acc
        tags = torch.ones(len(ids), dtype=torch.long)
        tags[:self._vision] = 0
        return [[states, {"pooled_output": None, "minimax_token_tags": tags}]]


class FakeLLM:
    """Stand-in for the Qwen3.5 prompt-enhancer LLM: answers like the real one (thinking + JSON)."""

    def __init__(self, answer=None):
        self.calls = []
        self.answer = answer or ('<think>plan</think>{"expanded_caption":"A detailed caption about <Picture 1>.",'
                                 '"aspect_ratio":"3:2"}')

    def tokenize(self, text, **kw):
        self.calls.append({"text": text, **kw})
        return {"qwen35": [[(1, 1.0)]]}

    def generate(self, tokens, **kw):
        self.calls[-1]["sampling"] = kw
        return [1, 2, 3]

    def decode(self, ids):
        return self.answer


class FakeImageVAE:
    """H3 Image VAE stand-in on the real grid: 16 px cells, 24 channels, one latent frame."""

    def __init__(self):
        self.encodes = []

    def encode(self, image):
        self.encodes.append(tuple(image.shape))
        g = image[..., :3].float().mean(dim=3)[:1]                                      # [1, H, W]
        cells = torch.nn.functional.avg_pool2d(g.unsqueeze(1), 16)[:, 0]                # [1, h, w]
        return (cells * 4.0 - 2.0).view(1, 1, 1, *cells.shape[1:]).repeat(1, 24, 1, 1, 1)

    def decode(self, z):
        g = torch.sigmoid(z[0].mean(dim=0))                                             # [T, h, w]
        img = torch.nn.functional.interpolate(g.unsqueeze(1), scale_factor=16)[:, 0]
        return img.unsqueeze(-1).repeat(1, 1, 1, 3)
