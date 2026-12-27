import os
import unittest
from pathlib import Path

import filetype
from filetype.types import Type

# Absolute path to fixtures directory
FIXTURES = os.path.dirname(os.path.abspath(__file__)) + "/fixtures"


class TestFileType(unittest.TestCase):
    def test_guess_file_path(self):
        kind = filetype.guess(FIXTURES + "/sample.jpg")
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, "image/jpeg")
        self.assertEqual(kind.extension, "jpg")

    def test_guess_buffer(self):
        buf = bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08])
        kind = filetype.guess(buf)
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, "image/jpeg")
        self.assertEqual(kind.extension, "jpg")

    def test_guess_buffer_invalid(self):
        buf = bytearray([0xFF, 0x00, 0x00, 0x00, 0x00])
        kind = filetype.guess(buf)
        self.assertTrue(kind is None)

    def test_guess_memoryview(self):
        buf = memoryview(bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08]))
        kind = filetype.guess(buf)
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, "image/jpeg")
        self.assertEqual(kind.extension, "jpg")


class TestFileTypeExtension(unittest.TestCase):
    def test_guess_extension_file_path(self):
        ext = filetype.guess_extension(FIXTURES + "/sample.jpg")
        self.assertTrue(ext is not None)
        self.assertEqual(ext, "jpg")

    def test_guess_extension_buffer(self):
        buf = bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08])
        ext = filetype.guess_extension(buf)
        self.assertTrue(ext is not None)
        self.assertEqual(ext, "jpg")

    def test_guess_extension_buffer_invalid(self):
        buf = bytearray([0xFF, 0x00, 0x00, 0x00, 0x00])
        ext = filetype.guess_extension(buf)
        self.assertTrue(ext is None)

    def test_guess_extension_memoryview(self):
        buf = memoryview(bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08]))
        ext = filetype.guess_extension(buf)
        self.assertTrue(ext is not None)
        self.assertEqual(ext, "jpg")


class TestFileTypeMIME(unittest.TestCase):
    def test_guess_mime_file_path(self):
        mime = filetype.guess_mime(FIXTURES + "/sample.jpg")
        self.assertTrue(mime is not None)
        self.assertEqual(mime, "image/jpeg")

    def test_guess_mime_buffer(self):
        buf = bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08])
        mime = filetype.guess_mime(buf)
        self.assertTrue(mime is not None)
        self.assertEqual(mime, "image/jpeg")

    def test_guess_mime_buffer_invalid(self):
        buf = bytearray([0xFF, 0x00, 0x00, 0x00, 0x00])
        mime = filetype.guess_mime(buf)
        self.assertTrue(mime is None)

    def test_guess_mime_memoryview(self):
        buf = memoryview(bytearray([0xFF, 0xD8, 0xFF, 0x00, 0x08]))
        mime = filetype.guess_mime(buf)
        self.assertTrue(mime is not None)
        self.assertEqual(mime, "image/jpeg")

    def test_guess_video_invalid(self):
        buf = bytearray(
            [
                0x0,
                0x0,
                0x0,
                0x0,
                0x66,
                0x74,
                0x79,
                0x70,
                0xF2,
                0xF2,
                0xF2,
                0xF2,
                0xF6,
                0xF2,
                0xF2,
                0x90,
            ]
        )
        mime = filetype.guess_mime(buf)
        self.assertTrue(mime is None)

    def test_guess_image_invalid(self):
        buf = bytearray([0x49, 0x49, 0x2A, 0x0])
        mime = filetype.guess_mime(buf)
        self.assertTrue(mime is None)

    def test_guess_pathlike(self):
        kind = filetype.guess(Path(__file__).parent / "fixtures" / "sample.jpg")
        self.assertIsNotNone(kind)
        self.assertEqual(kind.extension, "jpg")
        self.assertEqual(kind.mime, "image/jpeg")

    def test_get_type(self):
        self.assertEqual(filetype.get_type(ext="jpg").mime, "image/jpeg")
        self.assertEqual(filetype.get_type(mime="image/png").extension, "png")
        self.assertIsNone(filetype.get_type(ext="nonexistent_ext_xyz"))

    def test_add_type(self):
        class CustomType(Type):
            def __init__(self):
                super().__init__(mime="application/x-custom", extension="cst")

            def match(self, buf):
                return buf[:4] == b"CSTM"

        custom = CustomType()
        filetype.add_type(custom)
        try:
            kind = filetype.guess(b"CSTM1234")
            self.assertIsNotNone(kind)
            self.assertEqual(kind.extension, "cst")
            self.assertEqual(kind.mime, "application/x-custom")
        finally:
            filetype.types.remove(custom)

        with self.assertRaises(TypeError):
            filetype.add_type(CustomType)
