
#!/usr/bin/env python3

import base64
import json
import re
from pathlib import Path

SOURCE = Path("index.wsif")
TEMPLATE = Path("woas-merged.htm")
OUTPUT = Path("BookOnAStick-v0.9.1-reconstructed.htm")


def ecma_decode(text):
    text = re.sub(
        r"\\u([0-9a-f]{4})",
        lambda m: chr(int(m.group(1), 16)),
        text
    )
    return text.replace("\\\\", "\\")


def js_encode(value):
    return (
        json.dumps(value, ensure_ascii=True, indent=2)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


wsif = SOURCE.read_text(encoding="utf-8")
html = TEMPLATE.read_text(encoding="utf-8")

expected = int(
    re.search(r"^woas\.pages:\s*(\d+)", wsif, re.M)[1]
)

titles = []
attrs = []
timestamps = []
pages = []

position = re.search(
    r"^woas\.page\.title:", wsif, re.M
).start()

while position < len(wsif):
    remaining = wsif[position:]

    if not remaining.strip():
        break

    header, separator, rest = remaining.partition("\n\n")

    if not separator:
        raise ValueError("Incomplete WSIF header")

    fields = {}

    for line in header.splitlines():
        key, value = line.split(":", 1)
        fields[key.removeprefix("woas.page.")] = value.strip()

    title = ecma_decode(fields["title"])
    attr = int(fields["attributes"])
    timestamp = int(fields.get("last_modified", "0"))
    encoding = fields["encoding"]
    boundary = "--" + fields["boundary"] + "\n"

    if fields["disposition"] != "inline":
        raise ValueError(f"External content: {title}")

    if not rest.startswith(boundary):
        raise ValueError(f"Missing start boundary: {title}")

    rest = rest[len(boundary):]
    end_marker = "\n" + boundary
    end = rest.find(end_marker)

    if end == -1:
        raise ValueError(f"Missing end boundary: {title}")

    content = rest[:end]

    consumed = (
        len(header) + 2
        + len(boundary)
        + end
        + len(end_marker)
    )

    position += consumed

    if "length" in fields:
        declared = int(fields["length"])
        actual = len(
            content.encode("utf-16-le", errors="surrogatepass")
        ) // 2

        if declared != actual:
            print(
                f"WARNING: Length mismatch: {title} "
                f"({declared} != {actual})"
            )

    if attr & 2:
        if encoding != "8bit/base64":
            raise ValueError(f"Invalid encryption encoding: {title}")

        data = base64.b64decode(content)
        remainder = len(data) % 16

        if remainder:
            print(f"Trimming {remainder} encrypted bytes: {title}")
            data = data[:-remainder]

        content = list(data)

    elif attr & 8:
        if encoding != "8bit/base64":
            raise ValueError(f"Invalid image encoding: {title}")

        content = (
            "data:" + fields["mime"]
            + ";base64," + content
        )

    elif encoding == "8bit/base64":
        if not attr & 4:
            content = base64.b64decode(content).decode("latin-1")

    elif encoding == "ecma/plain":
        content = ecma_decode(content)

    elif encoding != "8bit/plain":
        raise ValueError(f"Unknown encoding: {encoding}")

    titles.append(title)
    attrs.append(attr)
    timestamps.append(timestamp)
    pages.append(content)

    print(f"{len(titles):3d}: {title}")

    while position < len(wsif) and wsif[position] in "\r\n":
        position += 1


if not (
    len(titles)
    == len(attrs)
    == len(timestamps)
    == len(pages)
    == expected
):
    raise ValueError("Page count mismatch")

if len(set(titles)) != expected:
    raise ValueError("Duplicate page titles")

if "Main Page" not in titles:
    raise ValueError("Main Page missing")


arrays = {
    "page_titles": titles,
    "page_attrs": attrs,
    "page_mts": timestamps,
    "pages": pages,
}

for name, values in arrays.items():
    pattern = rf"var {name}\s*=\s*\[\s*\];"

    html, count = re.subn(
        pattern,
        lambda m: f"var {name} = {js_encode(values)};",
        html,
        count=1
    )

    if count != 1:
        raise ValueError(f"Cannot locate empty array: {name}")


OUTPUT.write_text(html, encoding="utf-8")

print()
print(f"Successfully embedded {expected} pages.")
print(f"Output: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size:,} bytes")
