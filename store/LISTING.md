# Chrome Web Store listing content

Ready-to-paste draft. Keep the store name different from the browser-facing
`manifest.json` name if you want an English-friendly listing; the browser name
remains `一键获取掘金评论`.

## Store name (<= 75 chars)

```
Juejin Comment Exporter (一键获取掘金评论)
```

## Summary (<= 132 chars)

```
Export all comments and replies from any Juejin article to CSV and HTML with one click. Free, local, no uploads.
```

## Category

Developer Tools

## Detailed description

```
Export every comment and reply from a Juejin (掘金) article into CSV and HTML files, without leaving the page.

WHAT IT DOES
- Crawls all top-level comments and second-level replies from any https://juejin.cn/post/* article using Juejin's public comment APIs.
- Shows a small floating panel in the lower-right corner. It stays collapsed as a 48px button until you click it.
- Live progress, status and log output, with Pause / Continue controls.
- Built-in rate limiting (short pauses every 100 comments, longer pauses every 1000) to be gentle on the platform.
- Downloads two files when finished, stopped, or on error:
  * <title>_<id>_<date>_评论.csv — UTF-8 with BOM, opens cleanly in Excel / Numbers.
  * <title>_<id>_<date>_评论.html — self-contained HTML with replies nested under their parent comment.
- The interface uses Shadow DOM, so the article's own layout and styles are not affected.

HOW TO USE
1. Sign in to Juejin in the same browser profile.
2. Open any Juejin article.
3. Click the blue floating button, then "开始爬取并下载".
4. Use 暂停 / 继续 if you need to pause.
5. The CSV and HTML files download automatically when the crawl finishes.

PRIVACY
Everything runs in your browser. No comment data, credentials, or analytics are sent to the developer or any third-party server. Exported files are saved directly to your Downloads folder. See the privacy policy link on this listing.

PERMISSIONS
- "downloads" is used only to save the generated CSV and HTML files.
- Host access is limited to https://*.juejin.cn/* because that is the only site the extension works on.
- No cookies, scripting, or storage permissions are requested.

Support and source code: https://github.com/johntheprime/juejin-comments
```

## Privacy policy URL

Use a stable public URL, for example GitHub Pages:

```
https://johntheprime.github.io/juejin-comments/privacy-policy/
```

See `store/README.md` for how to enable that URL.

## Images

- **Store icon:** `icons/icon128.png` (128x128, already in the project).
- **Screenshots:** at least one is required. Capture 1280x800 or 640x400 PNGs of a real Juejin article with:
  1. the collapsed 48px blue button visible in the lower-right corner;
  2. the expanded panel during a crawl (progress + log lines);
  3. optionally, the exported HTML file open in a browser.
- **Small promo (440x280):** optional, but listings with one rank above those without.
