from .optional_audio_nodes import RHOptionalLoadAudio
from .optional_image_nodes import (
    NODE_CLASS_MAPPINGS as _IMAGE_NODES,
    NODE_DISPLAY_NAME_MAPPINGS,
)
from .optional_video_nodes import RHOptionalLoadVideo

NODE_CLASS_MAPPINGS = {
    **_IMAGE_NODES,
    "RHOptionalLoadVideo": RHOptionalLoadVideo,
    "RHOptionalLoadAudio": RHOptionalLoadAudio,
}
