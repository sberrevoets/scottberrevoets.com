"""Preserve Blog-only feeds after assigning posts to topic categories."""

from pelican import signals


def write_blog_feeds(generator, writer):
    posts = [article for article in generator.articles if article.category.slug != "til"]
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
