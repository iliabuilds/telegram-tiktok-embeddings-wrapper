# Changelog

- 2026-12-26: More fallback preview services: Instagram tries `instagramkk.com`, then `instagramfix.com`; TikTok tries `tiktokez.com`, whose logo on dead links does not count as a preview. (Opus 5.6)
- 2026-12-26: Removed `/play`, `/party` and `/leave` with all party and duration code; `PARTY_INVITE_RESET_MINUTES` is no longer read. (Opus 5.6)
- 2026-12-26: Message text, links and names are escaped, so a message with `<` next to a link is wrapped instead of being rejected by Telegram. (Opus 5.6)
- 2026-12-26: An Instagram link that `oginstagram.com` cannot show is tried on `instagramkk.com` before the bot gives up. (Opus 5.6)
- 2026-12-26: `start.sh`, `stop.sh` and `update.sh` work from the folder they are in instead of a fixed `/srv` path; the README clones from the current repository address. (Opus 5.6)
- 2026-12-26: Removed `/dota` and `/settaggroup`, which only set the tag list for it. `/play`, `/party` and `/leave` stay. (Opus 5.6)
- 2026-12-26: The default Instagram preview domain is `oginstagram.com` (12 of 12 test posts, `instagramkk.com` 9 of 12); the preview check also accepts a page whose `og:image` loads, which is how it serves photos. An existing `domains.json` keeps its value until `/setdomain instagram.com oginstagram.com`. (Opus 5.6)
- 2026-12-26: The default TikTok preview domain is `tnktok.com`: `kksav.com` returned no media for live videos. An existing `domains.json` keeps its value until `/setdomain tiktok.com tnktok.com`. (Opus 5.6)
- 2026-12-26: A link is replaced only when its preview really leads to a video or an image; otherwise the original message stays and the bot is silent. Links whose domain is not followed by "/" are ignored, so a message cannot point the check at another host. (Opus 5.6)
- 2026-12-26: Removed the Twitter / X link wrapper; Twitter entries in a saved `domains.json` are ignored on load. (Opus 5.6)
