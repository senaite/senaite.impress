# -*- coding: utf-8 -*-
#
# This file is part of SENAITE.IMPRESS.
#
# SENAITE.IMPRESS is free software: you can redistribute it and/or
# modify it under the terms of the GNU General Public License as
# published by the Free Software Foundation, version 2.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA
# 02110-1301 USA.
#
# Copyright 2018-2025 by it's authors.
# Some rights reserved, see README and LICENSE.

"""Images of the attachments in the size and orientation of the report

Photos of phones and cameras have 12 megapixels and more. Embedded as they
are, they make large PDFs, and photos taken upright show on their side:
the camera stores them in landscape with an EXIF tag for the orientation,
which the PDF renderer ignores.

`scale_image` turns the data of an attachment into an image of at most
`MAX_SIZE` pixels on the long side, upright. The scaled images are not
stored in the database, see `senaite.impress.imagecache`.
"""

from io import BytesIO

from PIL import Image

# Long side of an image in the report in pixels. An image takes at most
# the width of the page content (about 18 cm) or 75 % of its height (about
# 19 cm), so this gives about 260 dpi or more. Small table text on photos
# of method documents stays readable.
MAX_SIZE = 2000

# Image types that are scaled and re-encoded for the report. Other files,
# e.g. SVG, which PIL cannot open, are embedded as they are
RASTER_TYPES = (
    "image/bmp",
    "image/gif",
    "image/jpeg",
    "image/png",
    "image/tiff",
    "image/webp",
)

# JPEG quality of the scaled images
JPEG_QUALITY = 85

# Image modes with transparency, kept as PNG
TRANSPARENT_MODES = ("RGBA", "LA", "P")

# EXIF tag of the orientation
ORIENTATION_TAG = 274

# Transposition that turns an image of the given EXIF orientation upright,
# as in `PIL.ImageOps.exif_transpose`. That function fails in Pillow 6.2 on
# Python 2 when it writes back the EXIF data, so it is not used.
ORIENTATION_TRANSPOSE = {
    2: Image.FLIP_LEFT_RIGHT,
    3: Image.ROTATE_180,
    4: Image.FLIP_TOP_BOTTOM,
    5: Image.TRANSPOSE,
    6: Image.ROTATE_270,
    7: Image.TRANSVERSE,
    8: Image.ROTATE_90,
}


def open_image(data):
    """Return the PIL image of the data, or None for other files

    Images larger than the limit of PIL are not opened either.
    """
    try:
        return Image.open(BytesIO(data))
    except (IOError, Image.DecompressionBombError):
        return None


def get_orientation(image):
    """Return the EXIF orientation of the image, 1 when it has none
    """
    return image.getexif().get(ORIENTATION_TAG, 1) or 1


def make_upright(image, orientation):
    """Return the image turned upright according to its EXIF orientation
    """
    method = ORIENTATION_TRANSPOSE.get(orientation)
    return image.transpose(method) if method is not None else image


def reduce_image(image, max_size=MAX_SIZE):
    """Return the image reduced to at most `max_size` on the long side

    A JPEG is decoded in a reduced size right away (`draft`), which is
    much faster than decoding it in full size first.
    """
    image.draft("RGB", (max_size, max_size))
    image.thumbnail((max_size, max_size), Image.LANCZOS)
    return image


def get_output_format(image):
    """Return PNG for images with transparency, otherwise JPEG
    """
    return "PNG" if image.mode in TRANSPARENT_MODES else "JPEG"


def to_bytes(image, image_format):
    """Return the image saved in the given format
    """
    output = BytesIO()
    if image_format == "JPEG":
        image.convert("RGB").save(
            output, "JPEG", quality=JPEG_QUALITY, optimize=True)
    else:
        image.save(output, image_format, optimize=True)
    return output.getvalue()


def scale_image(data, max_size=MAX_SIZE):
    """Return the image data scaled and upright for the report

    Returns a tuple of the data and its MIME type, or None when the data
    is no image PIL can open.
    """
    image = open_image(data)
    if image is None:
        return None
    image_format = get_output_format(image)
    orientation = get_orientation(image)
    image = make_upright(reduce_image(image, max_size), orientation)
    scaled = to_bytes(image, image_format)
    return scaled, "image/{}".format(image_format.lower())
