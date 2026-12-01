from dataclasses import dataclass
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


@dataclass
class Schema:
    inputs: list
    outputs: list
    node_id: str = 'LoadAudio'
    display_name: str = 'Load Audio'
    search_aliases: list | None = None
    category: str = 'audio'
    description: str = ''


class OptionalAudioTests(unittest.TestCase):
    def setUp(self):
        self.schema = Schema([SimpleNamespace(options=['voice.wav'])], ['AUDIO'])
        self.native = type('NativeLoadAudio', (), {
            'define_schema': Mock(return_value=self.schema),
            'validate_inputs': Mock(side_effect=lambda value: True if value.endswith('.wav') else 'invalid audio'),
            'fingerprint_inputs': Mock(return_value='native-hash'),
            'execute': Mock(return_value=SimpleNamespace(result=('decoded audio',))),
        })
        io = SimpleNamespace(
            Combo=SimpleNamespace(Input=lambda name, **kwargs: SimpleNamespace(name=name, **kwargs)),
            UploadType=SimpleNamespace(audio='audio'),
            NodeOutput=lambda *args: SimpleNamespace(result=args),
        )
        spec = importlib.util.spec_from_file_location('optional_audio_under_test',
            Path(__file__).parents[1] / 'optional_audio_nodes.py')
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'comfy_api.latest': SimpleNamespace(io=io),
                                      'comfy_extras.nodes_audio': SimpleNamespace(LoadAudio=self.native)}):
            spec.loader.exec_module(module)
        self.node = module.RHOptionalLoadAudio

    def test_none_returns_null_without_calling_any_native_file_operation(self):
        schema = self.node.define_schema()
        self.assertEqual((schema.inputs[0].name, schema.inputs[0].default, schema.outputs),
                         ('audio', 'none', ['AUDIO']))
        self.assertEqual(schema.inputs[0].options, ['none', 'voice.wav'])
        self.assertEqual(self.schema.inputs[0].options, ['voice.wav'])
        for value in ('none', ' None '):
            self.assertIs(self.node.validate_inputs(value), True)
            self.assertEqual(self.node.fingerprint_inputs(value), 'rh-optional-audio:none')
            self.assertEqual(self.node.execute(value).result, (None,))
        for method in ('validate_inputs', 'fingerprint_inputs', 'execute'):
            getattr(self.native, method).assert_not_called()

    def test_real_file_keeps_native_validation_and_audio_decoding(self):
        path = 'platform_assets_v1/user/none.wav'
        self.assertIs(self.node.validate_inputs(path), True)
        self.assertEqual(self.node.validate_inputs('missing'), 'invalid audio')
        self.assertEqual(self.node.fingerprint_inputs(path), 'native-hash')
        self.assertEqual(self.node.execute(path).result, ('decoded audio',))
        self.native.execute.assert_called_once_with(path)
