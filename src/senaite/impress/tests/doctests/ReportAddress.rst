Report address
--------------

The report prints the postal address of the client and of the laboratory.
The address fields hold UTF-8 encoded strings. Zip code and city are joined
to one line, which must work for names with characters outside of ASCII.

Running this test from the buildout directory::

    bin/test test_textual_doctests -t ReportAddress


Test Setup
..........

    >>> from senaite.impress.analysisrequest.reportview import format_address

The city "Zurich" with an u umlaut, as UTF-8 encoded string:

    >>> city = "Z\xc3\xbcrich"


Address lines
.............

    >>> address = {
    ...     "address": "Main Street 1",
    ...     "zip": "8001",
    ...     "city": city,
    ...     "country": "Switzerland",
    ... }

    >>> lines = format_address(address)
    >>> lines
    [u'Main Street 1', u'8001 Z\xfcrich', u'Switzerland']

Empty fields are left out:

    >>> format_address({"address": "", "zip": "", "city": city,
    ...                 "country": ""})
    [u'Z\xfcrich']

An AT address field returns a list of records, the first one is used:

    >>> format_address([{"city": city}])
    [u'Z\xfcrich']

    >>> format_address(None)
    []
