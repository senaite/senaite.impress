# -*- coding: utf-8 -*-
#
# This file is part of SENAITE.IMPRESS.
#
# SENAITE.IMPRESS is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, version 2.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
# details.
#
# You should have received a copy of the GNU General Public License along with
# this program; if not, write to the Free Software Foundation, Inc., 51
# Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
#
# Copyright 2018-2025 by it's authors.
# Some rights reserved, see README and LICENSE.

from bika.lims import api
from senaite.impress import config
from senaite.impress import senaiteMessageFactory as _
from senaite.impress.interfaces import ITemplateFinder
from zope.component import getUtility
from zope.interface import implementer
from zope.schema.interfaces import IVocabularyFactory
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary


@implementer(IVocabularyFactory)
class TemplateVocabulary(object):
    def __call__(self, context):
        finder = getUtility(ITemplateFinder)
        templates = finder.get_templates()
        items = [SimpleTerm(t[0], t[0], t[0]) for t in templates]
        return SimpleVocabulary(items)

TemplateVocabularyFactory = TemplateVocabulary()  # noqa


@implementer(IVocabularyFactory)
class PaperformatVocabulary(object):
    def __call__(self, context):
        formats = dict(config.PAPERFORMATS)

        # merge custom formats from the registry
        custom = api.get_registry_record(
            "senaite.impress.paperformats")
        if custom:
            for record in custom:
                key = record.get("key")
                if not key:
                    continue
                formats[key] = {
                    "name": record.get("title", key),
                    "page_width": record.get(
                        "page_width", 210.0),
                    "page_height": record.get(
                        "page_height", 297.0),
                }

        items = []
        for k, v in formats.items():
            title = "{} {}x{}mm".format(
                v.get("name", k),
                v["page_width"],
                v["page_height"])
            items.append(SimpleTerm(k, k, title))
        return SimpleVocabulary(items)

PaperformatVocabularyFactory = PaperformatVocabulary()  # noqa


@implementer(IVocabularyFactory)
class OrientationVocabulary(object):
    def __call__(self, context):
        items = []
        for format in ["portrait", "landscape"]:
            items.append(SimpleTerm(format, format, _(format)))
        return SimpleVocabulary(items)

OrientationVocabularyFactory = OrientationVocabulary()  # noqa


@implementer(IVocabularyFactory)
class SampleCodeVocabulary(object):
    def __call__(self, context):
        items = [
            SimpleTerm("barcode", "barcode", _(u"Barcode")),
            SimpleTerm("qrcode", "qrcode", _(u"QR code")),
            SimpleTerm("none", "none", _(u"None")),
        ]
        return SimpleVocabulary(items)


SampleCodeVocabularyFactory = SampleCodeVocabulary()  # noqa


@implementer(IVocabularyFactory)
class ReleaseModeVocabulary(object):
    def __call__(self, context):
        items = [
            SimpleTerm("signatures", "signatures", _(u"Signatures")),
            SimpleTerm("electronic", "electronic",
                       _(u"Electronic release statement")),
            SimpleTerm("both", "both",
                       _(u"Signatures and electronic release statement")),
        ]
        return SimpleVocabulary(items)


ReleaseModeVocabularyFactory = ReleaseModeVocabulary()  # noqa


@implementer(IVocabularyFactory)
class AccreditationLogoVocabulary(object):
    def __call__(self, context):
        items = [
            SimpleTerm("auto", "auto", _(u"Automatic")),
            SimpleTerm("show", "show", _(u"Always")),
            SimpleTerm("hide", "hide", _(u"Never")),
        ]
        return SimpleVocabulary(items)


AccreditationLogoVocabularyFactory = AccreditationLogoVocabulary()  # noqa


@implementer(IVocabularyFactory)
class AttachmentImagesVocabulary(object):
    def __call__(self, context):
        items = [
            SimpleTerm("scaled", "scaled", _(u"Scaled and upright")),
            SimpleTerm("original", "original", _(u"Original files")),
        ]
        return SimpleVocabulary(items)


AttachmentImagesVocabularyFactory = AttachmentImagesVocabulary()  # noqa
