"""Preserve Blog-only feeds after assigning posts to topic categories."""

from pelican import signals


def write_blog_feeds(generator, writer):
    posts = [article for article in generator.articles if article.category.slug != "til"]
    blog_category_articles = [
        article.source_path
        for article in generator.articles
        if article.category.slug == "blog"
    ]
    blog_feed_enabled = any(
        generator.settings.get(setting)
        for setting in ("BLOG_FEED_ATOM", "BLOG_FEED_RSS")
    )
    if blog_category_articles and blog_feed_enabled:
        sources = ", ".join(blog_category_articles)
        raise RuntimeError(
            "Category slug 'blog' is reserved for the Blog-only feed. "
            "Assign these articles an explicit Category with a different slug: "
            f"{sources}"
        )

    for setting, feed_type in (("BLOG_FEED_ATOM", "atom"), ("BLOG_FEED_RSS", "rss")):
        path = generator.settings.get(setting)
        if path:
            writer.write_feed(
                posts,
                generator.context,
                path,
                path,
                feed_title="blog",
                feed_type=feed_type,
            )


def register():
    signals.article_writer_finalized.connect(write_blog_feeds)
