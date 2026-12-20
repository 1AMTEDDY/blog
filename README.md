# Peterson Nwoko’s blog

[Read the blog](https://blogs.petersonwoko.com/) · [RSS feed](https://blogs.petersonwoko.com/feed.xml)

The static pages are ready to serve with GitHub Pages from main and / (root). The custom domain is blogs.petersonwoko.com. Set the blogs CNAME in DNS to 1amteddy.github.io.

## Publish an article

1. Copy a file in `_posts/` to a new lowercase hyphenated slug ending in .html. The filename determines its URL.
2. Edit the opening JSON, keeping one blank line before the article HTML. Use YYYY-MM-DD for the date. Put matching publication URLs in links or use {} for an original. Only include trusted HTML.
3. Run `python3 build.py` with Python 3.10 or later. This regenerates the index, full-text search, article pages, sitemap and RSS feed. If you remove a post, remove its generated directory too.
4. Preview with `python3 -m http.server 4174`. Commit both source and rendered changes, then push to main.

Articles are a snapshot. New posts on other platforms are not imported automatically.
