PDF Download
------------

The download action sends the generated PDF back to the browser, which
saves it as a file. The file is named after the samples of the report.

Running this test from the buildout directory:

    bin/test test_textual_doctests -t PDFDownload

Test Setup
..........

Needed Imports

    >>> from senaite.impress.actions.providers import get_pdf_filename


File name of the downloaded PDF
...............................

A report of one sample is named after the sample:

    >>> get_pdf_filename(["W-0001"])
    'W-0001.pdf'

A report of a few samples names all of them:

    >>> get_pdf_filename(["W-0001", "W-0002", "W-0003"])
    'W-0001_W-0002_W-0003.pdf'

A report of more samples names the first one and the number of the others:

    >>> get_pdf_filename(["W-0001", "W-0002", "W-0003", "W-0004", "W-0005"])
    'W-0001_+4.pdf'

Without samples, the default name is used:

    >>> get_pdf_filename([])
    'report.pdf'
