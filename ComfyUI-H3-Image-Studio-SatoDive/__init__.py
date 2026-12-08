"""H3 Image Studio - SatoDive.

MiniMax H3 Image - text to image, picture edit (up to 16 references) and character swap - in ONE studio node with
a mode switch, fed by ComfyUI's native loaders. Needs a ComfyUI build with the native MiniMax H3 Image node
(MiniMaxH3ImageConditioning in comfy_extras/nodes_minimax_h3.py).
"""

from typing_extensions import override

from comfy_api.latest import ComfyExtension, io

VERSION = "3.2.3"
WEB_DIRECTORY = "./web"

try:
    from .h3img.nodes import NODES
except Exception as error:  # show why instead of silently missing nodes
    import traceback
    traceback.print_exc()
    print(f"[H3 Image Studio - SatoDive] failed to load: {error}. This pack needs a ComfyUI build with native "
          "MiniMax H3 Image support (MiniMaxH3ImageConditioning).")
    NODES = []


class H3ImageStudioExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return NODES


async def comfy_entrypoint() -> H3ImageStudioExtension:
    return H3ImageStudioExtension()


__all__ = ["comfy_entrypoint", "WEB_DIRECTORY"]
