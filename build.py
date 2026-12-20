"""Render trusted _posts/*.html into a static GitHub Pages site. Python 3.10+."""
from pathlib import Path
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape as esc, unescape
from xml.etree import ElementTree as ET
import json
import re

ROOT = Path(__file__).resolve().parent
BASE = 'https://' + (ROOT / 'CNAME').read_text().strip() + '/'
NAME = 'Peterson Nwoko'
BLOG = 'Peterson Nwoko’s Blog'
SUMMARY = 'Field notes on cloud infrastructure, Kubernetes and DevOps by Peterson Nwoko, a platform engineer and CTO in Lagos.'
PROFILES = {'Medium':'https://medium.com/@petersonwoko', 'DEV':'https://dev.to/petersonwoko',
            'AWS Builder Center':'https://builder.aws.com/community/@peterson'}


def read_post(path):
    meta, body = path.read_text(encoding='utf-8').split('\n\n', 1)
    post = json.loads(meta)
    if not re.fullmatch('[a-z0-9-]+', path.stem) or not body.strip():
        raise ValueError(path)
    day = datetime.strptime(post['date'], '%Y-%m-%d').replace(tzinfo=timezone.utc)
    text = unescape(re.sub('<[^>]+>', ' ', body))
    art = 'assets/' + post['topic'].lower() + '.svg'
    if not (ROOT / art).is_file():
        art = 'assets/engineering.svg'
    return dict(post, slug=path.stem, day=day, body=body, art=art,
                search=' '.join(text.split()).lower(),
                minutes=max(1,round(len(text.split())/220)))


def icon(d):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><path d="{d}"/></svg>'


external = icon('M6 18 18 6M6 6h12v12')
arrow = icon('M3 12h17m-7-7 7 7-7 7')
back = icon('M21 12H4m7-7-7 7 7 7')
rss = icon('M4 5a15 15 0 0 1 15 15M4 11a9 9 0 0 1 9 9M6 19a1 1 0 1 0-2 0 1 1 0 0 0 2 0')
search = icon('M17 10a7 7 0 1 0-14 0 7 7 0 1 0 14 0M15 15l6 6')
moon = icon('M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10Z')
sun = icon('M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2')
pin = icon('M15 4l5 5-4 1-4 6-1 4-7-7 4-1 6-4ZM7 16l-5 5')


def links(items):
    return ''.join(f'<a href="{esc(url)}">{esc(label)} {external}</a>' for label,url in items.items())


def render(content, post=None):
    prefix = '../' if post else './'
    path = post['slug']+'/' if post else ''
    title = esc(post['title']+' | '+NAME if post else BLOG)
    desc = esc(post['description'] if post else SUMMARY)
    kind = 'article' if post else 'website'
    picture = post['art'] if post else 'assets/cloud.svg'
    target = ROOT / path
    target.mkdir(exist_ok=True)
    (target/'index.html').write_text(f'''<!doctype html>
<html lang="en" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}{picture}">
<link rel="icon" href="{prefix}assets/favicon.svg">
<link rel="alternate" type="application/rss+xml" title="{BLOG}" href="{prefix}feed.xml">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem("reading-theme")||"auto"}}catch{{}}</script>
<link rel="stylesheet" href="{prefix}styles.css">
<script defer src="{prefix}blog.js"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="wrap">
<a class="brand" href="{prefix}"><img src="{prefix}assets/peterson.jpg" alt="" width="42" height="42">{NAME}</a>
<nav aria-label="Main">
<a href="{prefix}#articles">Articles</a>
<a href="https://petersonwoko.com/">Portfolio {external}</a>
<a class="rss" href="{prefix}feed.xml" aria-label="RSS feed" title="RSS feed">{rss}</a>
<button id="theme" aria-label="Toggle dark mode" hidden>{moon}{sun}</button>
</nav>
</div></header>
<main id="main" class="wrap">
{content}
</main>
<footer><div class="wrap">
<div><p>I also write on</p><div class="links">{links(PROFILES)}</div></div>
<a href="{prefix}feed.xml">{rss} RSS feed</a>
<a href="#top">Back to top</a>
</div></footer>
</body></html>''',encoding='utf-8')


def meta(p):
    day = p['day'].strftime('%b %d, %Y').replace(' 0',' ')
    return f'<span class="meta"><b>{esc(p["topic"])}</b><time datetime="{p["date"]}">{day}</time><span>{p["minutes"]} min read</span></span>'


def home(posts):
    featured = posts[0]
    title = esc(featured['title'].split(':')[0])
    options = ''.join(f'<option>{esc(t)}</option>' for t in sorted({p['topic'] for p in posts}))
    rows = []
    for p in posts:
        rows.append(f'''<li data-topic="{esc(p['topic'])}" data-search="{esc(p['search'])}"><a class="row" href="{p['slug']}/">
    <img src="{p['art']}" alt="" loading="lazy" width="800" height="520">
    <div>{meta(p)}<h3>{esc(p['title'])}</h3><p>{esc(p['description'])}</p></div>{arrow}
  </a></li>''')
    render(f'''<h1 class="sr">{BLOG}</h1>
<section aria-label="Featured article">
<a class="feature" href="{featured['slug']}/">
  <div>{meta(featured)}
    <h2>{title}</h2>
    <p>{esc(featured['description'])}</p>
    <span class="read">Read article {arrow}</span>
  </div>
  <div class="scene"><img src="{featured['art']}" alt="" width="800" height="520" fetchpriority="high"><span class="flag">{pin} Featured</span></div>
</a>
</section>
<section id="articles">
  <div class="tools"><h2>All articles <span id="count">{len(posts)}</span></h2>
    <div id="filters" hidden>
      <label>{search}<input type="search" id="query" aria-label="Search articles" placeholder="Search articles"></label>
      <select id="topic" aria-label="Filter by topic"><option value="">All topics</option>{options}</select>
    </div>
  </div>
  <p id="result" role="status" class="sr"></p>
  <div id="empty" hidden><p>No articles match your search.</p><button id="clear">Clear filters</button></div>
  <ul class="posts">{''.join(rows)}</ul>
</section>''')


def article(p, following):
    contents = []
    def heading(match):
        label = match[1]
        anchor = re.sub('[^a-z0-9]+','-',unescape(label).lower()).strip('-')
        anchor = f's{len(contents)+1}-{anchor}'
        contents.append(f'<li><a href="#{anchor}">{label}</a></li>')
        return f'<h2 id="{anchor}">{label}</h2>'
    body = re.sub('<h2>(.*?)</h2>', heading, p['body'])
    toc = f'<details><summary>In this article</summary><ul>{"".join(contents)}</ul></details>' if contents else ''
    copies = f'<div class="copies"><p>Also published on</p><div class="links">{links(p["links"])}</div></div>' if p.get('links') else ''
    render(f'''<article>
<a class="back" href="../#articles">{back} All articles</a>
{meta(p)}
<h1>{esc(p['title'])}</h1>
<a class="author" href="https://petersonwoko.com/"><img src="../assets/peterson.jpg" alt="" width="35" height="35">{NAME}</a>
{toc}
<div class="prose">{body}</div>
{copies}
<a class="next" href="../{following['slug']}/"><span>Read next {arrow}</span><strong>{esc(following['title'])}</strong></a>
</article>''',p)


def feeds(posts):
    root = ET.Element('rss',version='2.0')
    channel = ET.SubElement(root,'channel')
    for tag,value in [('title',BLOG),('link',BASE),('description',SUMMARY),('language','en')]:
        ET.SubElement(channel,tag).text=value
    urls = ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    ET.SubElement(ET.SubElement(urls,'url'),'loc').text=BASE
    for p in posts:
        item = ET.SubElement(channel,'item')
        url = BASE+p['slug']+'/'
        ET.SubElement(ET.SubElement(urls,'url'),'loc').text=url
        for tag,value in [('title',p['title']),('link',url),('guid',url),('description',p['description']),
                          ('category',p['topic']),('pubDate',format_datetime(p['day']))]:
            ET.SubElement(item,tag).text=value
    for tree,filename in [(root,'feed.xml'),(urls,'sitemap.xml')]:
        ET.indent(tree)
        ET.ElementTree(tree).write(ROOT/filename,encoding='utf-8',xml_declaration=True)
    (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')


if __name__=='__main__':
    posts = sorted(map(read_post,sorted((ROOT/'_posts').glob('*.html'))),key=lambda p:p['day'],reverse=True)
    home(posts)
    for i,p in enumerate(posts):
        article(p,posts[(i+1)%len(posts)])
    feeds(posts)
    print(f'Built {len(posts)} posts')
