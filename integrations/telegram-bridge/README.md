# Telegram bridge (third-party base + local patch)

The author, Ivan Zhuk, experimented with reaching Grok Bot from Telegram using an **open-source project by someone else**:

- Upstream: **grokbot-telegram-bridge** by Stephen S. Brouhard and contributors,
  <https://github.com/ssbrouhard/grokbot-telegram-bridge>, **MIT License**
  (Copyright (c) 2026 grokbot-telegram-bridge contributors). Unofficial; not affiliated with xAI or Telegram.
- The upstream code is **not** included in this repository. Install it from upstream.
- `local-changes.patch` contains the local modifications made on top of upstream commit `4d97172`. **Author of the local changes: Ivan Zhuk.** The MIT
  license permits modification and redistribution provided the copyright and license notice are kept; the
  notice is reproduced in [`../../THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md). The patch contains
  upstream context lines and is therefore MIT-licensed as a derivative.

## What the patch changes (150 added / 13 removed lines in 5 files)

- Authorizes allow-listed **group chats** (by chat id) in addition to private chats, and logs dropped updates
  (type, id, title, sender id) to help find the right ids.
- Delivers files/images that a bot sends **mid-turn** to the Telegram chat that started the turn, without a
  configured mirror chat; progress text stays mirror-only.
- **Local file fallback** when the gateway returns no bytes for an attachment: only absolute paths that resolve
  (after symlinks) to a regular, non-empty file under allowed roots, at most 20 MB. Unreadable attachments are
  skipped instead of failing the whole delivery.
- Faster polling with a shorter backoff.
- Tests for the new behaviour (local fallback rejects paths outside the roots, symlinks, traversal and missing
  files; mid-turn attachment delivery).

## Verified

On a fresh clone of upstream at `4d97172`: 97 tests, 97 pass. After `git apply local-changes.patch`: 99 tests,
99 pass (`node --test`, Node 24).

## Status

Honest status: the bridge is **currently not running and not maintained** by the author (decision of
2026-12-01; its watchdog routine was paused earlier). It is listed because the patch and the authorization
choices are the author's own work, not as a production component. Note that allowing groups by chat id alone
is a deliberately looser rule than upstream's private-chat-plus-user allowlist.
