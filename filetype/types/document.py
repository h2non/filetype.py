# -*- coding: utf-8 -*-

from __future__ import absolute_import

import struct

from .base import Type

_OOXML_PREFIXES = (
    (
        b"word/",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ),
    (
        b"ppt/",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ),
    (
        b"xl/",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ),
)


class ZippedDocumentBase(Type):
    def match(self, buf):
        # start by checking for ZIP local file header signature
        if len(buf) < 4 or buf[:4] != b"PK\x03\x04":
            return False

        return bool(self.match_document(buf))

    def match_document(self, buf):
        raise NotImplementedError

    def compare_bytes(self, buf, subslice, start_offset):
        sl = len(subslice)

        if start_offset + sl > len(buf):
            return False

        return buf[start_offset:start_offset + sl] == subslice

    def search_signature(self, buf, start, rangeNum):
        signature = b"PK\x03\x04"
        length = len(buf)

        end = start + rangeNum
        end = length if end > length else end

        if start >= end:
            return -1

        try:
            return buf.index(signature, start, end)
        except ValueError:
            return -1


class OpenDocument(ZippedDocumentBase):
    def match_document(self, buf):
        # Check if first file in archive is the identifying file
        if not self.compare_bytes(buf, b"mimetype", 0x1E):
            return

        # Check content of mimetype file if it matches current mime
        return self.compare_bytes(buf, bytes(self.mime, "ASCII"), 0x26)


class OfficeOpenXml(ZippedDocumentBase):
    def match_document(self, buf):
        pos = 0
        buf_len = len(buf)
        while pos != -1 and pos + 30 <= buf_len:
            if buf[pos:pos + 4] != b"PK\x03\x04":
                return False

            flags = struct.unpack_from("<H", buf, pos + 6)[0]
            compressed_size, uncompressed_size, filename_len, extra_len = (
                struct.unpack_from("<IIHH", buf, pos + 18)
            )

            ft = self.match_filename(buf, pos + 30, filename_len)
            if ft is not None:
                return ft

            pos = self._next_local_header(
                buf,
                pos,
                flags,
                compressed_size,
                uncompressed_size,
                filename_len,
                extra_len,
            )

        return False

    def _zip64_compressed_size(self, buf, extra_start, extra_end, uncompressed_size):
        extra_pos = extra_start
        while extra_pos + 4 <= extra_end:
            header_id, block_size = struct.unpack_from("<HH", buf, extra_pos)
            block_start = extra_pos + 4
            block_end = block_start + block_size
            if block_end > extra_end:
                return None
            if header_id == 0x0001:
                offset = 8 if uncompressed_size == 0xFFFFFFFF else 0
                if block_size >= offset + 8:
                    return struct.unpack_from("<Q", buf, block_start + offset)[0]
                return None
            extra_pos = block_end
        return None

    def _next_local_header(
        self,
        buf,
        pos,
        flags,
        compressed_size,
        uncompressed_size,
        filename_len,
        extra_len,
    ):
        buf_len = len(buf)
        extra_start = pos + 30 + filename_len
        data_start = extra_start + extra_len
        if data_start >= buf_len:
            return -1

        is_zip64 = compressed_size == 0xFFFFFFFF
        if is_zip64:
            entry_size = self._zip64_compressed_size(
                buf, extra_start, data_start, uncompressed_size
            )
        else:
            entry_size = compressed_size

        has_data_descriptor = (flags & 0x08) != 0
        if not has_data_descriptor and entry_size is not None:
            return data_start + entry_size

        if entry_size:
            candidate = data_start + entry_size
            if candidate + 4 <= buf_len:
                sig = buf[candidate:candidate + 4]
                if sig == b"PK\x03\x04":
                    return candidate
                if sig == b"PK\x07\x08":
                    dd_len = (
                        24
                        if is_zip64 or uncompressed_size == 0xFFFFFFFF
                        else 16
                    )
                    next_pos = candidate + dd_len
                    if (
                        next_pos + 4 <= buf_len
                        and buf[next_pos:next_pos + 4] == b"PK\x03\x04"
                    ):
                        return next_pos

        search_pos = data_start
        while search_pos < buf_len:
            cand = self.search_signature(buf, search_pos, buf_len - search_pos)
            if cand == -1:
                return -1
            if self._has_valid_data_descriptor(buf, data_start, cand):
                return cand
            search_pos = cand + 1
        return -1

    def _has_valid_data_descriptor(self, buf, data_start, cand):
        if cand - 16 >= data_start and buf[cand - 16:cand - 12] == b"PK\x07\x08":
            if struct.unpack_from("<I", buf, cand - 8)[0] == cand - 16 - data_start:
                return True
        if cand - 12 >= data_start:
            if struct.unpack_from("<I", buf, cand - 8)[0] == cand - 12 - data_start:
                return True
        if cand - 24 >= data_start and buf[cand - 24:cand - 20] == b"PK\x07\x08":
            if struct.unpack_from("<Q", buf, cand - 16)[0] == cand - 24 - data_start:
                return True
        if cand - 20 >= data_start:
            if struct.unpack_from("<Q", buf, cand - 16)[0] == cand - 20 - data_start:
                return True
        return False

    def match_filename(self, buf, offset, filename_len=None):
        if filename_len is not None:
            end = min(len(buf), offset + filename_len)
            name = buf[offset:end]
            for prefix, mime in _OOXML_PREFIXES:
                if name.startswith(prefix):
                    return self.mime == mime
            return None

        for prefix, mime in _OOXML_PREFIXES:
            if self.compare_bytes(buf, prefix, offset):
                return self.mime == mime
        return None


class Doc(Type):
    """
    Implements the Microsoft Word (Office 97-2003) document type matcher.
    """

    MIME = "application/msword"
    EXTENSION = "doc"

    def __init__(self):
        super(Doc, self).__init__(mime=Doc.MIME, extension=Doc.EXTENSION)

    def match(self, buf):
        if len(buf) > 515 and buf[0:8] == b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1":
            if buf[512:516] == b"\xEC\xA5\xC1\x00":
                return True
            if (
                len(buf) > 2142
                and (
                    b"\x00\x0A\x00\x00\x00MSWordDoc\x00\x10\x00\x00\x00Word.Document.8\x00\xF49\xB2q"
                    in buf[2075:2142]
                    or b"W\0o\0r\0d\0D\0o\0c\0u\0m\0e\0n\0t\0"
                    in buf[0x580:0x598]
                )
            ):
                return True
            if (
                len(buf) > 663 and buf[512:531] == b"R\x00o\x00o\x00t\x00 \x00E\x00n\x00t\x00r\x00y"
                and buf[640:663] == b"W\x00o\x00r\x00d\x00D\x00o\x00c\x00u\x00m\x00e\x00n\x00t"
            ):
                return True

        return False


class Docx(OfficeOpenXml):
    """
    Implements the Microsoft Word OOXML (Office 2007+) document type matcher.
    """

    MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    EXTENSION = "docx"

    def __init__(self):
        super(Docx, self).__init__(mime=Docx.MIME, extension=Docx.EXTENSION)


class Odt(OpenDocument):
    """
    Implements the OpenDocument Text document type matcher.
    """

    MIME = "application/vnd.oasis.opendocument.text"
    EXTENSION = "odt"

    def __init__(self):
        super(Odt, self).__init__(mime=Odt.MIME, extension=Odt.EXTENSION)


class Xls(Type):
    """
    Implements the Microsoft Excel (Office 97-2003) document type matcher.
    """

    MIME = "application/vnd.ms-excel"
    EXTENSION = "xls"

    def __init__(self):
        super(Xls, self).__init__(mime=Xls.MIME, extension=Xls.EXTENSION)

    def match(self, buf):
        if len(buf) > 520 and buf[0:8] == b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1":
            if buf[512:516] == b"\xFD\xFF\xFF\xFF" and (
                buf[518] == 0x00 or buf[518] == 0x02
            ):
                return True
            if buf[512:520] == b"\x09\x08\x10\x00\x00\x06\x05\x00":
                return True
            if (
                len(buf) > 2095
                and b"\xE2\x00\x00\x00\x5C\x00\x70\x00\x04\x00\x00Calc"
                in buf[1568:2095]
            ):
                return True

        return False


class Xlsx(OfficeOpenXml):
    """
    Implements the Microsoft Excel OOXML (Office 2007+) document type matcher.
    """

    MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    EXTENSION = "xlsx"

    def __init__(self):
        super(Xlsx, self).__init__(mime=Xlsx.MIME, extension=Xlsx.EXTENSION)


class Ods(OpenDocument):
    """
    Implements the OpenDocument Spreadsheet document type matcher.
    """

    MIME = "application/vnd.oasis.opendocument.spreadsheet"
    EXTENSION = "ods"

    def __init__(self):
        super(Ods, self).__init__(mime=Ods.MIME, extension=Ods.EXTENSION)


class Ppt(Type):
    """
    Implements the Microsoft PowerPoint (Office 97-2003) document type matcher.
    """

    MIME = "application/vnd.ms-powerpoint"
    EXTENSION = "ppt"

    def __init__(self):
        super(Ppt, self).__init__(mime=Ppt.MIME, extension=Ppt.EXTENSION)

    def match(self, buf):
        if len(buf) > 524 and buf[0:8] == b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1":
            if buf[512:516] == b"\xA0\x46\x1D\xF0":
                return True
            if buf[512:516] == b"\x00\x6E\x1E\xF0":
                return True
            if buf[512:516] == b"\x0F\x00\xE8\x03":
                return True
            if buf[512:516] == b"\xFD\xFF\xFF\xFF" and buf[522:524] == b"\x00\x00":
                return True
            if (
                len(buf) > 2096
                and buf[2072:2096]
                == b"\x00\xB9\x29\xE8\x11\x00\x00\x00MS PowerPoint 97"
            ):
                return True

        return False


class Pptx(OfficeOpenXml):
    """
    Implements the Microsoft PowerPoint OOXML (Office 2007+) document type matcher.
    """

    MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    EXTENSION = "pptx"

    def __init__(self):
        super(Pptx, self).__init__(mime=Pptx.MIME, extension=Pptx.EXTENSION)


class Odp(OpenDocument):
    """
    Implements the OpenDocument Presentation document type matcher.
    """

    MIME = "application/vnd.oasis.opendocument.presentation"
    EXTENSION = "odp"

    def __init__(self):
        super(Odp, self).__init__(mime=Odp.MIME, extension=Odp.EXTENSION)
