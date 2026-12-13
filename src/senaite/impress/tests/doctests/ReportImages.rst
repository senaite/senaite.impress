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

    >>> from plone.app.testing import setRoles
    >>> from plone.app.testing import TEST_USER_ID
    >>> from senaite.impress.reportimage import get_scaled_image
    >>> portal = self.portal
    >>> setRoles(portal, TEST_USER_ID, ["LabManager"])
    >>> client = api.create(portal.clients, "Client", Name="Happy Hills", ClientID="HH")

    >>> def new_attachment(data, filename, mimetype):
    ...     attachment = api.create(client, "Attachment")
    ...     field = attachment.getField("AttachmentFile")
    ...     field.set(attachment, data, filename=filename, mimetype=mimetype)
    ...     return attachment

    >>> view = MultiReportView([], self.request)
    >>> attachment = new_attachment(photo(800, 600), "photo.jpg", "image/jpeg")
    >>> url = api.get_url(attachment)

The images are scaled by default:

    >>> api.get_registry_record("senaite.impress.attachment_images")
    'scaled'
    >>> view.get_attachment_image_url(attachment, {}) == url + "/@@report_image"
    True

The report options choose the original files for a single publication:

    >>> options = {"report_options": {"attachment_images": "original"}}
    >>> view.get_attachment_image_url(attachment, options) == \
    ...     url + "/AttachmentFile"
    True

The control panel chooses them for all publications:

    >>> registry = getUtility(IRegistry)
    >>> registry["senaite.impress.attachment_images"] = "original"
    >>> view.get_attachment_image_url(attachment, {}) == url + "/AttachmentFile"
    True

    >>> registry["senaite.impress.attachment_images"] = "scaled"

Files that PIL cannot open, like an SVG, are embedded as they are, whatever
the option says:

    >>> svg = new_attachment(
    ...     b'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>',
    ...     "drawing.svg", "image/svg+xml")
    >>> view.get_attachment_image_url(svg, {}) == \
    ...     api.get_url(svg) + "/AttachmentFile"
    True

A truncated or damaged image is not scaled. `@@report_image` then redirects
to the original file, as for other files, instead of failing:

    >>> output = BytesIO()
    >>> Image.effect_noise((800, 600), 64).convert("RGB").save(output, "JPEG")
    >>> data = output.getvalue()
    >>> damaged = new_attachment(data[:len(data) // 2], "damaged.jpg", "image/jpeg")
    >>> get_scaled_image(damaged) is None
    True

The report fetches its images with the URL fetcher of the publisher, through
a subrequest that does not follow redirects by itself. The fetcher follows
the redirect, so the report gets the original file of the damaged image
instead of the body of the redirect:

The subrequest is authenticated like the request of the report, so the test
request carries the credentials of the test user:

    >>> import base64
    >>> from plone.app.testing import TEST_USER_NAME
    >>> from plone.app.testing import TEST_USER_PASSWORD
    >>> credentials = "{}:{}".format(TEST_USER_NAME, TEST_USER_PASSWORD)
    >>> auth = "Basic {}".format(base64.b64encode(credentials))
    >>> self.request.environ["HTTP_AUTHORIZATION"] = auth
    >>> self.request._auth = auth

    >>> from senaite.impress.publisher import Publisher
    >>> publisher = Publisher()
    >>> image_url = view.get_attachment_image_url(damaged, {})
    >>> image_url.endswith("/@@report_image")
    True
    >>> result = publisher.url_fetcher(image_url)
    >>> result["mime_type"]
    'image/jpeg'
    >>> result["string"] == data[:len(data) // 2]
    True
    >>> result["redirected_url"] == api.get_url(damaged) + "/AttachmentFile"
    True
