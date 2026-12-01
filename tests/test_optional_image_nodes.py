import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


class OptionalImageTests(unittest.TestCase):
    def setUp(self):
        self.native = type('NativeLoadImage', (), {
            'RETURN_TYPES': ('IMAGE', 'MASK'), 'FUNCTION': 'load_image',
            'INPUT_TYPES': classmethod(lambda cls: {'required': {
                'image': (['a.png', 'None', 'b.jpg'], {'image_upload': True})}}),
            'load_image': Mock(return_value=('pixels', 'mask')),
            'VALIDATE_INPUTS': Mock(return_value=True),
            'IS_CHANGED': Mock(return_value='native-content-hash'),
        })
        spec = importlib.util.spec_from_file_location('optional_image_under_test',
            Path(__file__).parents[1] / 'optional_image_nodes.py')
        self.module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'nodes': SimpleNamespace(LoadImage=self.native)}):
            spec.loader.exec_module(self.module)
        self.node = self.module.RHOptionalLoadImage

    def test_none_skips_all_native_file_operations(self):
        for value in ('none', 'None', 'NONE', ' none '):
            self.assertTrue(self.node.VALIDATE_INPUTS(value))
            self.assertEqual(self.node().load_image(value), (None, None))
            self.assertEqual(self.node.IS_CHANGED(value), 'rh-optional-image:none')
        for method in ('load_image', 'VALIDATE_INPUTS', 'IS_CHANGED'):
            getattr(self.native, method).assert_not_called()

    def test_actual_image_reuses_native_decode_mask_validation_and_cache(self):
        self.assertTrue(self.node.VALIDATE_INPUTS('a.png'))
        self.assertEqual(self.node().load_image('a.png'), ('pixels', 'mask'))
        self.assertEqual(self.node.IS_CHANGED('a.png'), 'native-content-hash')
        for method in ('load_image', 'VALIDATE_INPUTS', 'IS_CHANGED'):
            getattr(self.native, method).assert_called_once_with('a.png')

    def test_broken_actual_files_are_not_silently_skipped(self):
        self.native.VALIDATE_INPUTS.return_value = 'Invalid image file: missing.png'
        self.assertEqual(self.node.VALIDATE_INPUTS('missing.png'), 'Invalid image file: missing.png')
        self.native.load_image.side_effect = OSError('broken file')
        with self.assertRaisesRegex(OSError, 'broken file'):
            self.node().load_image('broken.png')

    def test_only_one_node_registered_and_ordinary_load_image_remains_unchanged(self):
        self.assertEqual(set(self.module.NODE_CLASS_MAPPINGS), {'RHOptionalLoadImage'})
        self.assertEqual(self.node.INPUT_TYPES()['required']['image'],
            (['none', 'a.png', 'b.jpg'], {'image_upload': True, 'default': 'none'}))
        self.assertEqual(self.native.INPUT_TYPES()['required']['image'][0], ['a.png', 'None', 'b.jpg'])
        self.assertEqual(self.node.RETURN_TYPES, ('IMAGE', 'MASK'))
        self.assertEqual(self.node.FUNCTION, 'load_image')

    def test_empty_string_null_and_real_filenames_are_not_none_sentinel(self):
        for value in ('', None, False, 0, [], {}, 'none.png', 'dir/none', 'none [output]'):
            self.assertFalse(self.module.is_empty_image(value))


if __name__ == '__main__':
    unittest.main()
