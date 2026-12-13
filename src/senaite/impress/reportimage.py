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

"""Image of an attachment as embedded in the report

`<attachment URL>/@@report_image` returns the image scaled and upright,
see `senaite.impress.images`, and keeps it in memory for the next request,
see `senaite.impress.imagecache`. Only images re-encoded by PIL are
returned. Other files are redirected to the regular download of the
attachment, so uploaded content is never served inline from here.
"""

from bika.lims import api
from Products.Five.browser import BrowserView
from senaite.impress import logger
from senaite.impress.imagecache import cache
from senaite.impress.images import MAX_SIZE
from senaite.impress.images import scale_image

# Regular download of the file of an attachment
DOWNLOAD_NAME = "AttachmentFile"


def get_file_data(attachment):
    """Return the data and the name of the file of the attachment
    """
    field = attachment.getAttachmentFile()
    return str(field.data), field.filename


def get_cache_key(attachment):
    """Return the key of the scaled image of the attachment

    A changed or replaced file changes the modification date and usually
    the size, so its image is scaled anew.
    """
    field = attachment.getAttachmentFile()
    modified = str(attachment.modified())
    return api.get_uid(attachment), modified, field.get_size(), MAX_SIZE


def get_scaled_image(attachment):
    """Return the scaled image data and its MIME type, or None

    The scaled image is taken from the cache, or scaled and kept there.
    """
    key = get_cache_key(attachment)
    scaled = cache.get(key)
    if scaled is not None:
        return scaled
    data, filename = get_file_data(attachment)
    try:
        scaled = scale_image(data)
    except (IOError, SyntaxError, ValueError) as exc:
        # a truncated or damaged image, the renderer may still show part
        # of the original file
        logger.warning("Report image: {} cannot be scaled: {}".format(
            filename, exc))
        return None
    if scaled is None:
        logger.info("Report image: {} is not scaled".format(filename))
        return None
    cache.set(key, scaled)
    return scaled


class ReportImageView(BrowserView):
    """The image of an attachment in the size of the report
    """

    def __call__(self):
        scaled = get_scaled_image(self.context)
        if scaled is None:
            return self.redirect_to_download()
        return self.send_image(*scaled)

    def redirect_to_download(self):
        """Redirect to the regular download of the attachment
        """
        url = "{}/{}".format(self.context.absolute_url(), DOWNLOAD_NAME)
        return self.request.response.redirect(url)

    def send_image(self, data, content_type):
        """Return the scaled image data with its headers
        """
        response = self.request.response
        response.setHeader("Content-Type", content_type)
        response.setHeader("Content-Length", len(data))
        response.setHeader("X-Content-Type-Options", "nosniff")
        response.setHeader("Cache-Control", "private, no-cache")
        return data
