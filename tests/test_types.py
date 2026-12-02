# -*- coding: utf-8 -*-

from __future__ import absolute_import

import io
import os
import struct
import unittest
import zipfile

import filetype

# Absolute path to fixtures directory
FIXTURES = os.path.dirname(os.path.abspath(__file__)) + '/fixtures'


class TestFileType(unittest.TestCase):
    def test_guess_jpeg(self):
        img_path = FIXTURES + '/sample.jpg'
        with open(img_path, 'rb') as fp:
            for obj in (img_path, fp):
                kind = filetype.guess(obj)
                self.assertTrue(kind is not None)
                self.assertEqual(kind.mime, 'image/jpeg')
                self.assertEqual(kind.extension, 'jpg')
            # reset reader position test
            kind = filetype.guess(fp)
            self.assertTrue(kind is not None)
            self.assertEqual(kind.mime, 'image/jpeg')
            self.assertEqual(kind.extension, 'jpg')

    def test_guess_jpx(self):
        kind = filetype.guess(FIXTURES + '/sample.jpx')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/jpx')
        self.assertEqual(kind.extension, 'jpx')

    def test_guess_jxl(self):
        kind = filetype.guess(FIXTURES + '/sample.jxl')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/jxl')
        self.assertEqual(kind.extension, 'jxl')

    def test_guess_gif(self):
        kind = filetype.guess(FIXTURES + '/sample.gif')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/gif')
        self.assertEqual(kind.extension, 'gif')

    def test_guess_heic(self):
        kind = filetype.guess(FIXTURES + '/sample.heic')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/heic')
        self.assertEqual(kind.extension, 'heic')

    def test_guess_avif(self):
        kind = filetype.guess(FIXTURES + '/sample.avif')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/avif')
        self.assertEqual(kind.extension, 'avif')

    def test_guess_dds(self):
        kind = filetype.guess(FIXTURES + '/sample.dds')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/dds')
        self.assertEqual(kind.extension, 'dds')

    def test_guess_m4a(self):
        kind = filetype.guess(FIXTURES + '/sample.m4a')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'audio/mp4')
        self.assertEqual(kind.extension, 'm4a')

    def test_guess_mp4(self):
        kind = filetype.guess(FIXTURES + '/sample.mp4')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'video/mp4')
        self.assertEqual(kind.extension, 'mp4')

    def test_guess_png(self):
        kind = filetype.guess(FIXTURES + '/sample.png')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/png')
        self.assertEqual(kind.extension, 'png')

    def test_guess_tif(self):
        kind = filetype.guess(FIXTURES + '/sample.tif')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'image/tiff')
        self.assertEqual(kind.extension, 'tif')

    def test_guess_mov(self):
        kind = filetype.guess(FIXTURES + '/sample.mov')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'video/quicktime')
        self.assertEqual(kind.extension, 'mov')

    def test_guess_zstd(self):
        for name in 'sample.zst', 'sample_skippable.zst':
            kind = filetype.guess(FIXTURES + '/' + name)
            self.assertTrue(kind is not None)
            self.assertEqual(kind.mime, 'application/zstd')
            self.assertEqual(kind.extension, 'zst')

    def test_guess_doc(self):
        for name in 'sample.doc', 'sample_1.doc', 'sample_2.doc':
            kind = filetype.guess(os.path.join(FIXTURES, name))
            self.assertIsNotNone(kind)
            self.assertEqual(kind.mime, 'application/msword')
            self.assertEqual(kind.extension, 'doc')

    def test_guess_docx(self):
        for name in 'sample.docx', 'sample_1.docx':
            kind = filetype.guess(os.path.join(FIXTURES, name))
            self.assertTrue(kind is not None)
            self.assertEqual(kind.mime, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            self.assertEqual(kind.extension, 'docx')

    def test_guess_odt(self):
        kind = filetype.guess(FIXTURES + '/sample.odt')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.oasis.opendocument.text')
        self.assertEqual(kind.extension, 'odt')

    def test_guess_xls(self):
        kind = filetype.guess(FIXTURES + '/sample.xls')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.ms-excel')
        self.assertEqual(kind.extension, 'xls')

    def test_guess_xlsx(self):
        kind = filetype.guess(FIXTURES + '/sample.xlsx')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        self.assertEqual(kind.extension, 'xlsx')

    def test_guess_ods(self):
        kind = filetype.guess(FIXTURES + '/sample.ods')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.oasis.opendocument.spreadsheet')
        self.assertEqual(kind.extension, 'ods')

    def test_guess_ppt(self):
        kind = filetype.guess(FIXTURES + '/sample.ppt')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.ms-powerpoint')
        self.assertEqual(kind.extension, 'ppt')

    def test_guess_pptx(self):
        kind = filetype.guess(FIXTURES + '/sample.pptx')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.openxmlformats-officedocument.presentationml.presentation')
        self.assertEqual(kind.extension, 'pptx')

    def test_guess_odp(self):
        kind = filetype.guess(FIXTURES + '/sample.odp')
        self.assertTrue(kind is not None)
        self.assertEqual(kind.mime, 'application/vnd.oasis.opendocument.presentation')
        self.assertEqual(kind.extension, 'odp')

    def test_guess_ooxml_with_leading_entries(self):
        cases = [
            (
                'docx',
                'application/vnd.openxmlformats-officedocument.'
                'wordprocessingml.document',
                'word/document.xml',
            ),
            (
                'xlsx',
                'application/vnd.openxmlformats-officedocument.'
                'spreadsheetml.sheet',
                'xl/workbook.xml',
            ),
            (
                'pptx',
                'application/vnd.openxmlformats-officedocument.'
                'presentationml.presentation',
                'ppt/presentation.xml',
            ),
        ]
        for expected_ext, expected_mime, target_entry in cases:
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
                for i in range(5):
                    zf.writestr('[trash]/{:04d}.dat'.format(i), b'trash-data')
                zf.writestr(target_entry, b'<root/>')
                zf.writestr('[Content_Types].xml', b'<Types/>')
            kind = filetype.guess(buf.getvalue())
            self.assertIsNotNone(kind)
            self.assertEqual(kind.mime, expected_mime)
            self.assertEqual(kind.extension, expected_ext)

    def test_guess_docx_streaming_zip_with_leading_entries(self):
        class NonSeekableStream(io.RawIOBase):
            def __init__(self):
                self.data = bytearray()

            def writable(self):
                return True

            def seekable(self):
                return False

            def write(self, b):
                self.data.extend(b)
                return len(b)

        stream = NonSeekableStream()
        with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_STORED) as zf:
            zf.writestr('[trash]/0000.dat', b'prefix-PK\x03\x04-fake-header')
            zf.writestr('[trash]/0001.dat', b'more-trash')
            zf.writestr('word/document.xml', b'<w:document/>')
        kind = filetype.guess(bytes(stream.data))
        self.assertIsNotNone(kind)
        self.assertEqual(
            kind.mime,
            'application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document',
        )
        self.assertEqual(kind.extension, 'docx')

        plain_stream = NonSeekableStream()
        fake_ooxml = (
            b'PK\x03\x04\x14\x00\x00\x00\x00\x00'
            + b'\x00' * 20
            + b'word/document.xml'
        )
        with zipfile.ZipFile(
            plain_stream, 'w', compression=zipfile.ZIP_STORED
        ) as zf:
            zf.writestr('[trash]/0000.dat', fake_ooxml)
            zf.writestr('readme.txt', b'plain streaming zip')
        plain_kind = filetype.guess(bytes(plain_stream.data))
        self.assertIsNotNone(plain_kind)
        self.assertEqual(plain_kind.mime, 'application/zip')
        self.assertEqual(plain_kind.extension, 'zip')

    def test_guess_pptx_with_embedded_docx_not_misdetected_as_docx(self):
        embedded_docx = io.BytesIO()
        with zipfile.ZipFile(
            embedded_docx, 'w', compression=zipfile.ZIP_STORED
        ) as zf:
            zf.writestr('word/document.xml', b'<w:document/>')

        outer = io.BytesIO()
        with zipfile.ZipFile(outer, 'w', compression=zipfile.ZIP_STORED) as zf:
            zf.writestr('[Content_Types].xml', b'<Types/>')
            zf.writestr('ppt/presentation.xml', b'<p:presentation/>')
            zf.writestr(
                'ppt/embeddings/Object1.docx', embedded_docx.getvalue()
            )
        kind = filetype.guess(outer.getvalue())
        self.assertIsNotNone(kind)
        self.assertEqual(
            kind.mime,
            'application/vnd.openxmlformats-officedocument.'
            'presentationml.presentation',
        )
        self.assertEqual(kind.extension, 'pptx')

    def test_guess_docx_zip64_leading_entry(self):
        payload1 = b'abc'
        name1 = b'[trash]/0000.dat'
        extra1 = struct.pack('<HHQQ', 0x0001, 16, len(payload1), len(payload1))
        header1 = struct.pack(
            '<4sHHHHHIIIHH',
            b'PK\x03\x04',
            45,
            0,
            0,
            0,
            0,
            0,
            0xFFFFFFFF,
            0xFFFFFFFF,
            len(name1),
            len(extra1),
        )
        name2 = b'word/document.xml'
        header2 = struct.pack(
            '<4sHHHHHIIIHH',
            b'PK\x03\x04', 20, 0, 0, 0, 0, 0, 0, 0, len(name2), 0
        )
        data = header1 + name1 + extra1 + payload1 + header2 + name2
        kind = filetype.guess(data)
        self.assertIsNotNone(kind)
        self.assertEqual(
            kind.mime,
            'application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document',
        )
        self.assertEqual(kind.extension, 'docx')

    def test_guess_zip_not_misdetected_as_ooxml(self):
        buf = io.BytesIO()
        payload = b'PK\x03\x04\x14\x00\x00\x00\x00\x00' + b'\x00' * 20
        payload += b'word/document.xml'
        with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_STORED) as zf:
            zf.writestr('[trash]/0000.dat', payload)
            zf.writestr('readme.txt', b'plain zip')
        kind = filetype.guess(buf.getvalue())
        self.assertIsNotNone(kind)
        self.assertEqual(kind.mime, 'application/zip')
        self.assertEqual(kind.extension, 'zip')
