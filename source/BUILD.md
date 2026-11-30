# Book on a Stick — Build Instructions

## Historical Source

Originally created by Little Girl.

The historical development source was recovered
from the Wiki on a Stick SourceForge SVN repository,
revision 1676.

The source/original directory preserves the
recovered development files unchanged.

## Build Requirements

- PHP CLI
- Python 3.9 or newer
- A modern web browser

## Reconstructing Book on a Stick

From the repository root:

    cp -a source/original/boas /tmp/boas-build
    cp source/reconstruction/assemble_boas.py /tmp/boas-build/
    cd /tmp/boas-build
    php tools/make_woas.php woas=boas.htm debug=0
    python3 assemble_boas.py

The resulting file is:

    BookOnAStick-v0.9.1-reconstructed.htm

The reconstruction script embeds 131 wiki pages
from the original WSIF data into the assembled HTML.

This reconstruction is not guaranteed to be
byte-identical to the historical release.

## Preservation Editions

The source/editions directory contains eight
directly editable, self-contained HTML files.

Themes:
- Classic
- Dark
- Firefly Glow
- High Contrast

Layouts:
- Original
- Responsive

Modifications include updated external links,
embedded license text, additional color themes,
responsive CSS and mobile viewport support.

The editions can be modified directly using
a text editor. The reconstruction script builds
the historical baseline, not the eight themed
editions automatically.

## Known Limitations

The original Java-based saving mechanism is
incompatible with modern browsers.

Modern native saving support is not yet available.

The reconstruction script may report historical
WSIF length discrepancies and trim incomplete
encrypted blocks. Encrypted content recovery
has not been fully verified.

## Credits

Book on a Stick was originally created by
Little Girl and is derived from Wiki on a Stick.

The Tango project supplied most of the icons.
The original asset acknowledgments are preserved
in source/original/boas/files/README.

This is an independent preservation project.
