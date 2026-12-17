---
title: Privacy Policy
---

# Privacy Policy

**Effective date:** 2026-12-17

Juejin Comment Exporter (一键获取掘金评论) is a free, local-only browser extension
that exports comments from Juejin (掘金) articles you choose to open.

## Data we access

When you start an export on a Juejin article, the extension reads the publicly
visible comments and replies for that article through Juejin's own comment APIs.
Those requests are made from your browser and carry the session cookies you
already have for `juejin.cn` in that browser profile. The extension does not
read, copy, store, or transmit your cookies or login credentials.

## Data we do not collect

- We do not operate any server, analytics, telemetry, or tracking service.
- We do not upload comments, article content, or personal information anywhere.
- We do not sell or share any data with third parties.

## How exported data is handled

Comments are processed in your browser's memory and written to files you choose
to download. Those files are saved locally through the `downloads` permission.
We have no access to them after they leave your browser.

## Permissions

- `downloads` — only to save the generated CSV and HTML files.
- Host access to `https://*.juejin.cn/*` — only because that is the sole website
  the extension functions on.
- The extension does not request `cookies`, `scripting`, or `storage` permissions.

## Retention

The developer does not retain any data. Comment data held in memory is discarded
when you close the article tab.

## Contact

Questions or concerns can be filed at
<https://github.com/johntheprime/juejin-comments/issues>.
