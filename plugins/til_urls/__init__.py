"""Preserve the original TIL URLs while using Pelican's category archives."""

from pelican import signals


def set_til_urls(generator):
    for article in generator.articles:
        if article.category.slug == "til":
            article.override_url = f"til/{article.slug}/"
            article.override_save_as = f"til/{article.slug}/index.html"
            article.category.settings = {
                **article.category.settings,
                "CATEGORY_URL": "til.html",
                "CATEGORY_SAVE_AS": "til.html",
            }


def register():
    signals.article_generator_finalized.connect(set_til_urls)
