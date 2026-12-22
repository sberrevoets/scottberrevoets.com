"""Render page-provided Open Graph SVG templates as PNGs."""

from __future__ import annotations

import base64
import re
from html import escape
from html.parser import HTMLParser
from mimetypes import guess_type
from pathlib import Path
from urllib.parse import urlparse

import cairosvg
from pelican import signals


_WIDTH = 1200
_HEIGHT = 630
_SOURCE_TEMPLATE = re.compile(
    r'<template\s+id=["\']og-image-source["\']\s*>(.*?)</template>',
    re.IGNORECASE | re.DOTALL,
)
_IMAGE_TAGS = re.compile(r"\s*<meta\b(?=[^>]*(?:property|name)\s*=\s*['\"](?:og:image(?::[^'\"]+)?|twitter:image|twitter:card)['\"])[^>]*>", re.IGNORECASE)


class PageMetadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        attrs = dict(attrs)
        key = attrs.get("property") or attrs.get("name")
        if key and attrs.get("content"):
            self.meta[key.lower()] = attrs["content"]


def _embed_local_images(svg, output, site_url):
    site_host = urlparse(site_url).netloc
    image_ref = re.compile(r'(?P<prefix>\b(?:href|xlink:href)=["\'])(?P<url>[^"\']+)(?P<suffix>["\'])')

    def embed(match):
        url = match.group("url")
        parsed = urlparse(url)
        if parsed.netloc and parsed.netloc != site_host:
            return match.group(0)
        if parsed.scheme and parsed.scheme not in ("http", "https"):
            return match.group(0)
        local_path = output / parsed.path.lstrip("/")
        if not local_path.is_file():
            return match.group(0)
        mime_type = guess_type(local_path.name)[0] or "application/octet-stream"
        data = base64.b64encode(local_path.read_bytes()).decode("ascii")
        return f'{match.group("prefix")}data:{mime_type};base64,{data}{match.group("suffix")}'

    return image_ref.sub(embed, svg)


def _add_image_metadata(html, image_url, metadata):
    html = _IMAGE_TAGS.sub("", html)
    title = metadata.meta.get("og:title", "")
    description = metadata.meta.get("og:description", "")
    page_url = metadata.meta.get("og:url", "")
    tags = []
    if not metadata.meta.get("og:type"):
        tags.append('<meta property="og:type" content="website" />')
    tags.extend(
        [
            f'<meta property="og:image" content="{escape(image_url, quote=True)}" />',
            '<meta property="og:image:type" content="image/png" />',
            f'<meta property="og:image:width" content="{_WIDTH}" />',
            f'<meta property="og:image:height" content="{_HEIGHT}" />',
            f'<meta property="og:image:alt" content="{escape(title, quote=True)}" />',
            '<meta name="twitter:card" content="summary_large_image" />',
            f'<meta name="twitter:image" content="{escape(image_url, quote=True)}" />',
        ]
    )
    if not metadata.meta.get("twitter:title") and title:
        tags.append(f'<meta name="twitter:title" content="{escape(title, quote=True)}" />')
    if not metadata.meta.get("twitter:description") and description:
        tags.append(f'<meta name="twitter:description" content="{escape(description, quote=True)}" />')
    if not metadata.meta.get("og:url") and page_url:
        tags.append(f'<meta property="og:url" content="{escape(page_url, quote=True)}" />')
    return re.sub(
        r"</head\s*>", "\n".join(tags) + "\n</head>", html, count=1, flags=re.IGNORECASE
    )


def generate_images(pelican):
    output = Path(pelican.output_path)
    site_url = pelican.settings["SITEURL"].rstrip("/")

    for page_path in sorted(output.rglob("*.html")):
        relative = page_path.relative_to(output)
        source = page_path.read_text(encoding="utf-8")
        source_match = _SOURCE_TEMPLATE.search(source)
        metadata = PageMetadata()
        metadata.feed(source)
        if source_match:
            svg = source_match.group(1).strip()
        else:
            source_url = metadata.meta.get("og:image:source")
            if not source_url:
                continue
            source_path = output / urlparse(source_url).path.lstrip("/")
            if not source_path.is_file():
                continue
            svg = source_path.read_text(encoding="utf-8")
        svg = _embed_local_images(svg, output, site_url)

        image_relative = Path("og") / relative.with_suffix(".png")
        image_path = output / image_relative
        image_path.parent.mkdir(parents=True, exist_ok=True)
        image_path.with_suffix(".svg").write_text(svg, encoding="utf-8")
        cairosvg.svg2png(
            bytestring=svg.encode("utf-8"),
            write_to=str(image_path),
            output_width=_WIDTH,
            output_height=_HEIGHT,
        )

        image_url = f"{site_url}/{image_relative.as_posix()}"
        updated = _IMAGE_TAGS.sub("", source)
        updated = re.sub(r"\s*<meta\s+(?:property|name)=[\"']og:image:source[\"'][^>]*>", "", updated, flags=re.IGNORECASE)
        updated = _add_image_metadata(updated, image_url, metadata)
        updated = _SOURCE_TEMPLATE.sub("", updated, count=1)
        page_path.write_text(updated, encoding="utf-8")


def register():
    signals.finalized.connect(generate_images)
