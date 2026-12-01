"""Optional VIDEO input with native loading for selected files."""
from dataclasses import replace

from comfy_api.latest import io, ui
from comfy_extras.nodes_video import GetVideoComponents, LoadVideo


def is_empty_video(file):
    return isinstance(file, str) and file.strip().casefold() == "none"


class RHOptionalLoadVideo(LoadVideo):
    @classmethod
    def define_schema(cls):
        schema = super().define_schema()
        options = [file for file in schema.inputs[0].options if not is_empty_video(file)]
        return replace(
            schema,
            node_id="RHOptionalLoadVideo",
            display_name="灵图·可选加载视频",
            category="灵图AI",
            description="选择视频后输出原视频、图像帧、音频、帧率、位深和色彩空间。选择 none 时所有端口输出空值。",
            inputs=[io.Combo.Input("file", options=["none", *options], default="none",
                                   upload=io.UploadType.video)],
            outputs=[*schema.outputs, *GetVideoComponents.define_schema().outputs],
        )

    @classmethod
    def validate_inputs(cls, file):
        if is_empty_video(file):
            return True
        return super().validate_inputs(file)

    @classmethod
    def fingerprint_inputs(cls, file):
        if is_empty_video(file):
            return "rh-optional-video:none"
        return super().fingerprint_inputs(file)

    @classmethod
    def execute(cls, file):
        if is_empty_video(file):
            return io.NodeOutput(None, None, None, None, None, None, ui=ui.PreviewVideo([]))
        loaded = super().execute(file)
        video = loaded.result[0]
        components = GetVideoComponents.execute(video)
        return io.NodeOutput(video, *components.result, ui=loaded.ui)
