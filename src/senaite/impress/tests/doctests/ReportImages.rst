Report Images
-------------

The images of the attachments are embedded scaled and upright by default.
Photos taken upright are stored in landscape with an EXIF tag for the
orientation, which the PDF renderer ignores. The original files can be
chosen globally in the control panel or for a single publication in the
report options.

Running this test from the buildout directory:

    bin/test test_textual_doctests -t ReportImages

Test Setup
..........

Needed Imports

    >>> from io import BytesIO
    >>> from PIL import Image
    >>> from bika.lims import api
    >>> from senaite.impress.analysisrequest.reportview import MultiReportView
    >>> from senaite.impress.imagecache import ImageCache
    >>> from senaite.impress.images import scale_image
    >>> from plone.registry.interfaces import IRegistry
    >>> from zope.component import getUtility

Functional Helpers

    >>> def photo(width, height, orientation=1):
    ...     image = Image.new("RGB", (width, height), "white")
    ...     exif = image.getexif()
    ...     exif[274] = orientation
    ...     output = BytesIO()
    ...     image.save(output, "JPEG", exif=exif.tobytes())
    ...     return output.getvalue()

    >>> def size_of(data):
    ...     return Image.open(BytesIO(data)).size


Scaling
.......

A photo larger than the report needs is scaled to the long side:

    >>> data, mime_type = scale_image(photo(4000, 3000), max_size=2000)
    >>> size_of(data)
    (2000, 1500)
    >>> mime_type
    'image/jpeg'

A smaller photo keeps its size:

    >>> data, mime_type = scale_image(photo(800, 600), max_size=2000)
    >>> size_of(data)
    (800, 600)


Orientation
...........

A photo taken upright, stored in landscape with orientation 6 (rotate by
90 degrees), comes out upright:

    >>> data, mime_type = scale_image(photo(4000, 3000, orientation=6),
    ...                               max_size=2000)
    >>> size_of(data)
    (1500, 2000)

The tag is applied, so a viewer that reads it does not rotate the image
again:

    >>> Image.open(BytesIO(data)).getexif().get(274, 1)
    1


Other files
...........

Images with transparency stay PNG:

    >>> output = BytesIO()
    >>> Image.new("RGBA", (100, 100)).save(output, "PNG")
    >>> data, mime_type = scale_image(output.getvalue())
    >>> mime_type
    'image/png'

Files that are no image are not scaled:

    >>> scale_image(b"%PDF-1.4 no image") is None
    True


Cache
.....

The scaled images are kept in memory, limited by their size in bytes:

    >>> cache = ImageCache(max_bytes=10)
    >>> cache.set("a", (b"12345", "image/jpeg"))
    >>> cache.get("a")
    ('12345', 'image/jpeg')

    >>> cache.get("unknown") is None
    True

The least recently used image is dropped first when the limit is reached:

    >>> cache.set("b", (b"12345", "image/jpeg"))
    >>> cache.get("a")[0]
    '12345'
    >>> cache.set("c", (b"12345", "image/jpeg"))
    >>> cache.get("b") is None
    True
    >>> sorted(cache.items.keys())
    ['a', 'c']
    >>> cache.size
    10

Setting a key again replaces its value:

    >>> cache.set("a", (b"123", "image/png"))
    >>> cache.get("a")
    ('123', 'image/png')
    >>> cache.size
    8

An image larger than the whole cache is not kept:

    >>> cache.set("d", (b"12345678901", "image/jpeg"))
    >>> cache.get("d") is None
    True


Scaled or original images in the report
........................................

The portal stands in for an attachment, only its URL is used:

    >>> portal = self.portal
    >>> view = MultiReportView([], self.request)
    >>> url = api.get_url(portal)

The images are scaled by default:

    >>> api.get_registry_record("senaite.impress.attachment_images")
    'scaled'
    >>> view.get_attachment_image_url(portal, {}) == url + "/@@report_image"
    True

The report options choose the original files for a single publication:

    >>> options = {"report_options": {"attachment_images": "original"}}
    >>> view.get_attachment_image_url(portal, options) == \
    ...     url + "/AttachmentFile"
    True

The control panel chooses them for all publications:

    >>> registry = getUtility(IRegistry)
    >>> registry["senaite.impress.attachment_images"] = "original"
    >>> view.get_attachment_image_url(portal, {}) == url + "/AttachmentFile"
    True

    >>> registry["senaite.impress.attachment_images"] = "scaled"
