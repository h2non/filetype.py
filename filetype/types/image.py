from .base import Type
from .isobmff import IsoBmff


class Jpeg(Type):
    """
    Implements the JPEG image type matcher.
    """

    MIME = "image/jpeg"
    EXTENSION = "jpg"

    def __init__(self):
        super().__init__(mime=Jpeg.MIME, extension=Jpeg.EXTENSION)

    def match(self, buf):
        return len(buf) > 2 and buf[0] == 0xFF and buf[1] == 0xD8 and buf[2] == 0xFF


class Jpx(Type):
    """
    Implements the JPEG2000 image type matcher.
    """

    MIME = "image/jpx"
    EXTENSION = "jpx"

    def __init__(self):
        super().__init__(mime=Jpx.MIME, extension=Jpx.EXTENSION)

    def match(self, buf):
        return (
            len(buf) > 50
            and buf[0] == 0x00
            and buf[1] == 0x00
            and buf[2] == 0x00
            and buf[3] == 0x0C
            and buf[16:24] == b"ftypjp2 "
        )


class Jxl(Type):
    """
    Implements the JPEG XL image type matcher.
    """

    MIME = "image/jxl"
    EXTENSION = "jxl"

    def __init__(self):
        super().__init__(mime=Jxl.MIME, extension=Jxl.EXTENSION)

    def match(self, buf):
        return (len(buf) > 1 and buf[0] == 0xFF and buf[1] == 0x0A) or (
            len(buf) > 11
            and buf[0] == 0x00
            and buf[1] == 0x00
            and buf[2] == 0x00
            and buf[3] == 0x0C
            and buf[4] == 0x4A
            and buf[5] == 0x58
            and buf[6] == 0x4C
            and buf[7] == 0x20
            and buf[8] == 0x0D
            and buf[9] == 0x0A
            and buf[10] == 0x87
            and buf[11] == 0x0A
        )


class Apng(Type):
    """
    Implements the APNG image type matcher.
    """

    MIME = "image/apng"
    EXTENSION = "apng"

    def __init__(self):
        super().__init__(mime=Apng.MIME, extension=Apng.EXTENSION)

    def match(self, buf):
        if len(buf) > 8 and buf[:8] == bytearray([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]):
            # cursor in buf, skip already read 8 bytes
            i = 8
            while len(buf) > i:
                data_length = int.from_bytes(buf[i : i + 4], byteorder="big")
                i += 4

                chunk_type = buf[i : i + 4].decode("ascii", errors="ignore")
                i += 4

                # acTL chunk in APNG must appear before IDAT
                # IEND is end of PNG
                if chunk_type == "IDAT" or chunk_type == "IEND":
                    return False
                if chunk_type == "acTL":
                    return True

                # move to the next chunk by skipping data and crc (4 bytes)
                i += data_length + 4

        return False


class Png(Type):
    """
    Implements the PNG image type matcher.
    """

    MIME = "image/png"
    EXTENSION = "png"

    def __init__(self):
        super().__init__(mime=Png.MIME, extension=Png.EXTENSION)

    def match(self, buf):
        return len(buf) > 3 and buf[0] == 0x89 and buf[1] == 0x50 and buf[2] == 0x4E and buf[3] == 0x47


class Gif(Type):
    """
    Implements the GIF image type matcher.
    """

    MIME = "image/gif"
    EXTENSION = "gif"

    def __init__(self):
        super().__init__(
            mime=Gif.MIME,
            extension=Gif.EXTENSION,
        )

    def match(self, buf):
        return len(buf) > 2 and buf[0] == 0x47 and buf[1] == 0x49 and buf[2] == 0x46


class Webp(Type):
    """
    Implements the WEBP image type matcher.
    """

    MIME = "image/webp"
    EXTENSION = "webp"

    def __init__(self):
        super().__init__(
            mime=Webp.MIME,
            extension=Webp.EXTENSION,
        )

    def match(self, buf):
        return (
            len(buf) > 13
            and buf[0] == 0x52
            and buf[1] == 0x49
            and buf[2] == 0x46
            and buf[3] == 0x46
            and buf[8] == 0x57
            and buf[9] == 0x45
            and buf[10] == 0x42
            and buf[11] == 0x50
            and buf[12] == 0x56
            and buf[13] == 0x50
        )


class Cr2(Type):
    """
    Implements the CR2 image type matcher.
    """

    MIME = "image/x-canon-cr2"
    EXTENSION = "cr2"

    def __init__(self):
        super().__init__(
            mime=Cr2.MIME,
            extension=Cr2.EXTENSION,
        )

    def match(self, buf):
        return (
            len(buf) > 9
            and (
                (buf[0] == 0x49 and buf[1] == 0x49 and buf[2] == 0x2A and buf[3] == 0x0)
                or (buf[0] == 0x4D and buf[1] == 0x4D and buf[2] == 0x0 and buf[3] == 0x2A)
            )
            and buf[8] == 0x43
            and buf[9] == 0x52
        )


class Tiff(Type):
    """
    Implements the TIFF image type matcher.
    """

    MIME = "image/tiff"
    EXTENSION = "tif"

    def __init__(self):
        super().__init__(
            mime=Tiff.MIME,
            extension=Tiff.EXTENSION,
        )

    def match(self, buf):
        if len(buf) >= 16 and (
            (
                buf[0] == 0x49
                and buf[1] == 0x49
                and buf[2] == 0x2B
                and buf[3] == 0x00
                and buf[4] == 0x08
                and buf[5] == 0x00
                and buf[6] == 0x00
                and buf[7] == 0x00
            )
            or (
                buf[0] == 0x4D
                and buf[1] == 0x4D
                and buf[2] == 0x00
                and buf[3] == 0x2B
                and buf[4] == 0x00
                and buf[5] == 0x08
                and buf[6] == 0x00
                and buf[7] == 0x00
            )
        ):
            return True

        return (
            len(buf) > 9
            and (
                (buf[0] == 0x49 and buf[1] == 0x49 and buf[2] == 0x2A and buf[3] == 0x0)
                or (buf[0] == 0x4D and buf[1] == 0x4D and buf[2] == 0x0 and buf[3] == 0x2A)
            )
            and not (buf[8] == 0x43 and buf[9] == 0x52)
        )


class Bmp(Type):
    """
    Implements the BMP image type matcher.
    """

    MIME = "image/bmp"
    EXTENSION = "bmp"

    def __init__(self):
        super().__init__(
            mime=Bmp.MIME,
            extension=Bmp.EXTENSION,
        )

    def match(self, buf):
        # BITMAPFILEHEADER is 14 bytes: "BM" + size + reserved (must be 0) + pixel offset.
        # Matching only "BM" treats short ASCII like "BMW" as image/bmp (h2non/filetype#117).
        if len(buf) < 14:
            return False
        if buf[0] != 0x42 or buf[1] != 0x4D:
            return False
        return buf[6] == 0 and buf[7] == 0 and buf[8] == 0 and buf[9] == 0


class Jxr(Type):
    """
    Implements the JXR image type matcher.
    """

    MIME = "image/vnd.ms-photo"
    EXTENSION = "jxr"

    def __init__(self):
        super().__init__(
            mime=Jxr.MIME,
            extension=Jxr.EXTENSION,
        )

    def match(self, buf):
        return len(buf) > 2 and buf[0] == 0x49 and buf[1] == 0x49 and buf[2] == 0xBC


class Psd(Type):
    """
    Implements the PSD image type matcher.
    """

    MIME = "image/vnd.adobe.photoshop"
    EXTENSION = "psd"

    def __init__(self):
        super().__init__(
            mime=Psd.MIME,
            extension=Psd.EXTENSION,
        )

    def match(self, buf):
        return len(buf) > 3 and buf[0] == 0x38 and buf[1] == 0x42 and buf[2] == 0x50 and buf[3] == 0x53


class Ico(Type):
    """
    Implements the ICO image type matcher.
    """

    MIME = "image/x-icon"
    EXTENSION = "ico"

    def __init__(self):
        super().__init__(
            mime=Ico.MIME,
            extension=Ico.EXTENSION,
        )

    def match(self, buf):
        return len(buf) > 3 and buf[0] == 0x00 and buf[1] == 0x00 and buf[2] == 0x01 and buf[3] == 0x00


class Heic(IsoBmff):
    """
    Implements the HEIC image type matcher.
    """

    MIME = "image/heic"
    EXTENSION = "heic"

    def __init__(self):
        super().__init__(mime=Heic.MIME, extension=Heic.EXTENSION)

    def match(self, buf):
        if not self._is_isobmff(buf):
            return False

        major_brand, minor_version, compatible_brands = self._get_ftyp(buf)
        if major_brand == "heic":
            return True
        if major_brand in ["mif1", "msf1"] and "heic" in compatible_brands:
            return True
        return False


class Dcm(Type):
    MIME = "application/dicom"
    EXTENSION = "dcm"
    OFFSET = 128

    def __init__(self):
        super().__init__(mime=Dcm.MIME, extension=Dcm.EXTENSION)

    def match(self, buf):
        return (
            len(buf) > Dcm.OFFSET + 4
            and buf[Dcm.OFFSET + 0] == 0x44
            and buf[Dcm.OFFSET + 1] == 0x49
            and buf[Dcm.OFFSET + 2] == 0x43
            and buf[Dcm.OFFSET + 3] == 0x4D
        )


class Dwg(Type):
    """Implements the Dwg image type matcher."""

    MIME = "image/vnd.dwg"
    EXTENSION = "dwg"

    def __init__(self):
        super().__init__(mime=Dwg.MIME, extension=Dwg.EXTENSION)

    def match(self, buf):
        return buf[:4] == bytearray([0x41, 0x43, 0x31, 0x30])


class Xcf(Type):
    """Implements the Xcf image type matcher."""

    MIME = "image/x-xcf"
    EXTENSION = "xcf"

    def __init__(self):
        super().__init__(mime=Xcf.MIME, extension=Xcf.EXTENSION)

    def match(self, buf):
        return buf[:10] == bytearray([0x67, 0x69, 0x6D, 0x70, 0x20, 0x78, 0x63, 0x66, 0x20, 0x76])


class Avif(IsoBmff):
    """
    Implements the AVIF image type matcher.
    """

    MIME = "image/avif"
    EXTENSION = "avif"

    def __init__(self):
        super().__init__(mime=Avif.MIME, extension=Avif.EXTENSION)

    def match(self, buf):
        if not self._is_isobmff(buf):
            return False

        major_brand, minor_version, compatible_brands = self._get_ftyp(buf)
        if major_brand in ["avif", "avis"]:
            return True
        if major_brand in ["mif1", "msf1"] and "avif" in compatible_brands:
            return True
        return False


class Qoi(Type):
    """
    Implements the QOI image type matcher.
    """

    MIME = "image/qoi"
    EXTENSION = "qoi"

    def __init__(self):
        super().__init__(mime=Qoi.MIME, extension=Qoi.EXTENSION)

    def match(self, buf):
        return len(buf) > 3 and buf[0] == 0x71 and buf[1] == 0x6F and buf[2] == 0x69 and buf[3] == 0x66


class Dds(Type):
    """
    Implements the DDS image type matcher.
    """

    MIME = "image/dds"
    EXTENSION = "dds"

    def __init__(self):
        super().__init__(mime=Dds.MIME, extension=Dds.EXTENSION)

    def match(self, buf):
        return buf.startswith(b"\x44\x44\x53\x20")


class Cur(Type):
    """
    Implements the Windows Cursor image type matcher.
    """

    MIME = "image/x-icon"
    EXTENSION = "cur"

    def __init__(self):
        super().__init__(mime=Cur.MIME, extension=Cur.EXTENSION)

    def match(self, buf):
        return len(buf) > 3 and buf[0] == 0x00 and buf[1] == 0x00 and buf[2] == 0x02 and buf[3] == 0x00


class Cr3(Type):
    """
    Implements the Canon Raw 3 image type matcher.
    """

    MIME = "image/x-canon-cr3"
    EXTENSION = "cr3"

    def __init__(self):
        super().__init__(mime=Cr3.MIME, extension=Cr3.EXTENSION)

    def match(self, buf):
        return len(buf) > 11 and buf[4:12] == b"ftypcrx "
