"""One optional loader; native loaders and downstream execution stay unchanged."""
from nodes import LoadImage


def is_empty_image(image):
    return isinstance(image, str) and image.strip().casefold() == "none"


class RHOptionalLoadImage(LoadImage):
    CATEGORY = "灵图AI"
    DESCRIPTION = (
        "选择 none 时不检查、读取或解码文件，IMAGE/MASK 输出 None。"
        "有图时与原生 LoadImage 相同。请连接支持空图的输入；不会自动绕过普通下游节点。"
    )

    @classmethod
    def INPUT_TYPES(cls):
        inputs = super().INPUT_TYPES()
        values, options = inputs["required"]["image"]
        inputs["required"]["image"] = (
            ["none", *(value for value in values if not is_empty_image(value))],
            {**options, "default": "none"},
        )
        return inputs

    @classmethod
    def VALIDATE_INPUTS(cls, image):
        return True if is_empty_image(image) else super().VALIDATE_INPUTS(image)

    @classmethod
    def IS_CHANGED(cls, image):
        return "rh-optional-image:none" if is_empty_image(image) else super().IS_CHANGED(image)

    def load_image(self, image):
        return (None, None) if is_empty_image(image) else super().load_image(image)


NODE_CLASS_MAPPINGS = {"RHOptionalLoadImage": RHOptionalLoadImage}
NODE_DISPLAY_NAME_MAPPINGS = {"RHOptionalLoadImage": "灵图·可选加载图片"}
