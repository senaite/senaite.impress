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

"""Scaled report images kept in memory

A report fetches each image at least twice: for the preview and again
when it is saved. Scaling a photo of 12 megapixels takes about 0.1 to 0.3
seconds, so the scaled images are kept in memory, per process, up to
`MAX_BYTES`. The least recently used image is dropped first. Nothing is
stored in the database, and the cache is empty after a restart.
"""

from collections import OrderedDict
from threading import Lock

# Upper limit of the scaled images kept per process, about 200 photos
MAX_BYTES = 64 * 1024 * 1024


class ImageCache(object):
    """Least recently used cache of image data, limited by size in bytes
    """

    def __init__(self, max_bytes=MAX_BYTES):
        self.max_bytes = max_bytes
        self.items = OrderedDict()
        self.size = 0
        self.lock = Lock()

    def get(self, key):
        """Return the cached value of the key or None
        """
        with self.lock:
            value = self.items.pop(key, None)
            if value is not None:
                # put it back as the most recently used
                self.items[key] = value
            return value

    def set(self, key, value):
        """Keep the value, a tuple of the image data and its MIME type

        A value larger than the whole cache is not kept.
        """
        size = len(value[0])
        if size > self.max_bytes:
            return
        with self.lock:
            self.discard(key)
            self.items[key] = value
            self.size += size
            self.shrink()

    def discard(self, key):
        """Remove the key, the lock must be held
        """
        value = self.items.pop(key, None)
        if value is not None:
            self.size -= len(value[0])

    def shrink(self):
        """Drop the least recently used values until the limit is kept,
        the lock must be held
        """
        while self.size > self.max_bytes:
            key, value = self.items.popitem(last=False)
            self.size -= len(value[0])


# Cache of the process
cache = ImageCache()
