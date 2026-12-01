"""Optional AUDIO input with native loading for selected files."""
from dataclasses import replace

from comfy_api.latest import io
from comfy_extras.nodes_audio import LoadAudio


def is_empty_audio(audio):
    return isinstance(audio, str) and audio.strip().casefold() == "none"


class RHOptionalLoadAudio(LoadAudio):
    @classmethod
    def define_schema(cls):
        schema = super().define_schema()
        options = [audio for audio in schema.inputs[0].options if not is_empty_audio(audio)]
        return replace(
            schema,
            node_id="RHOptionalLoadAudio",
            display_name="灵图·可选加载音频",
            search_aliases=["optional audio", "load optional audio"],
            category="灵图AI",
            description="选择 none 时输出空音频；下游节点须支持空值。有文件时按原生 Load Audio 读取。",
            inputs=[io.Combo.Input("audio", options=["none", *options], default="none",
                                   upload=io.UploadType.audio)],
        )

    @classmethod
    def validate_inputs(cls, audio):
        if is_empty_audio(audio):
            return True
        return super().validate_inputs(audio)

    @classmethod
    def fingerprint_inputs(cls, audio):
        if is_empty_audio(audio):
            return "rh-optional-audio:none"
        return super().fingerprint_inputs(audio)

    @classmethod
    def execute(cls, audio):
        if is_empty_audio(audio):
            return io.NodeOutput(None)
        return super().execute(audio)

    load = execute
