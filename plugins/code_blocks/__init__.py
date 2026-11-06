"""Generate native code disclosures while highlighting Markdown code blocks."""

from html import escape

from pelican import signals
from pygments.formatters.html import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound


class CollapsibleCodeFormatter(HtmlFormatter):
    def __init__(self, lang_str="", **options):
        super().__init__(**options)
        self.language = lang_str.removeprefix("language-") or "text"

    def language_label(self):
        if self.language in ("text", "txt", "plaintext"):
            return ""
        try:
            return get_lexer_by_name(self.language).name
        except ClassNotFound:
            return self.language

    def _wrap_div(self, inner):
        label = escape(self.language_label())
        summary_label = '' if label else ' aria-label="Toggle code block"'
        yield 0, (
            f'<details class="code-block" open><summary{summary_label}>'
            '<span class="code-block-arrow" aria-hidden="true"></span>'
            f'<span>{label}</span></summary>'
        )
        yield from super()._wrap_div(inner)
        yield 0, '</details>\n'


def configure_formatter(pelican):
    config = pelican.settings["MARKDOWN"]["extension_configs"]["markdown.extensions.codehilite"]
    config["pygments_formatter"] = CollapsibleCodeFormatter
    config["guess_lang"] = False


def register():
    signals.initialized.connect(configure_formatter)
