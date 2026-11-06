# ScottBerrevoets.com

This repository contains the source for
[ScottBerrevoets.com](http://scottberrevoets.com). It uses
[Pelican](http://getpelican.com) to generate all content, including file and
directory structures. I'm using a custom Pelican theme. You may use this theme
for your own Pelican installation, but I can't help you out with customizations.

## Installation

```bash
$ pip3 install -r requirements.txt
```

## Writing

Because I always forget.

- Edit content, then run `$ pelican content` from the root
- To preview: `$ pelican --listen` (with `-r` for continuous regeneration)

## Blog archive

The Blog archive combines posts and TIL entries in chronological order, grouped
by year. Each entry shows its date and title, with a small TIL badge following
the title of each TIL entry.

## Code blocks

Code blocks are always collapsible and start expanded. Their headers show the
language specified in the Markdown fence. Plain-text blocks show only the arrow.

## Categories and TIL URLs

Category and tag archives use Pelican's default URLs, except for TIL. The
`til_urls` plugin preserves its existing category listing at `/til.html` and
entry URLs at `/til/{slug}/`, with Markdown exports at `/til/{slug}.md`.
Pelican generates these pages directly, without redirects or duplicate copies.
The shared article template uses the category to preserve the TIL layout.

Publishing also retains `/feeds/blog.atom.xml` and `/feeds/blog.rss.xml` for
Blog-only subscriptions. The `blog_feeds` plugin combines posts across topic
categories and excludes TIL entries. The main and TIL feeds keep their URLs.

## Contributing

Found a mistake, typo, or formatting error? Contributions are welcome! 

## License

- Code is published under the [MIT license](https://github.com/sberrevoets/scottberrevoets.com/blob/master/LICENSE)
- Content is published under [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/)
- Icons used are from tabler.io and distributed under the [MIT license](https://tabler.io/license)
