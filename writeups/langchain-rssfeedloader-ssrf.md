langchain rssfeedloader ssrf

this one is langchain-community 0.4.2, HEAD f425a3e. read only ssrf.

rss.py does this. RSSFeedLoader.lazy_load() in libs/community/langchain_community/document_loaders/rss.py calls feedparser.parse(url) then for every entry it just builds NewsURLLoader(urls=[entry.link]). no check on entry.link at all bro. no domain check. no private check, no loopback, no link-local, no redirect check. nothing.

then news.py, NewsURLLoader.lazy_load() in libs/community/langchain_community/document_loaders/news.py, it does newspaper.Article(url).download() and .parse(). thats just a plain requests GET. follows redirects by default. whatever it fetches comes back as Document.page_content.

so a rss or atom feed, the item link bits steer the server side fetches. same idea as a sitemap really. except SitemapLoader at least has restrict_to_same_domain. RSSFeedLoader has zero control on entry links. feed content is attacker controlled data and the loader just treats it like trusted fetch instructions.

in real life it goes like this. some app takes in user supplied or third party rss feeds. feed readers, news aggregation, rag stuff, news ingestion. thats like the normal default use of this loader.

attacker puts up a feed, or compromises one someone already subscribes to, and sticks an item link pointing internal. like http://169.254.169.254/latest/meta-data/ or http://localhost:8080/admin or some RFC1918 service. or even a public url that 302s internal, newspaper follows redirects yh.

app calls RSSFeedLoader(urls=[attacker_feed_url]).load(). server fetches the internal url and the internal response text comes back inside the Document. cloud metadata, internal admin pages, internal api responses, all flowing into Documents and downstream. vector store, llm context, user facing answers, all of it.

i proved it local, ran it 2026-12-09. poc is poc/langchain/poc_rss_ssrf.py, needs langchain-community 0.4.2, newspaper3k, lxml_html_clean. two localhost servers, feed on 127.0.0.1:8001, fake internal service on 127.0.0.1:8002 returning an html page with a neutral marker string. no live target, no real creds.

this is what it spat out, verbatim:

```
documents returned: 1
--- metadata: {'title': 'Internal Admin', 'link': 'http://127.0.0.1:8002/internal/admin', 'authors': [], 'language': '', 'description': '', 'publish_date': datetime.datetime(2026, 12, 1, 0, 0), 'feed': 'http://127.0.0.1:8001/feed.xml'}
--- page_content: 'Internal admin console\n\nCloud credentials: INTERNAL-ONLY-MARKER-7f3a9\n\nOnly reachable from inside the network.'
internal server hit: ['/internal/admin']
RESULT: VULNERABLE — internal secret exfiltrated into Document
```

yh the internal service got hit and its marker came back inside Document.page_content. confirmed.
