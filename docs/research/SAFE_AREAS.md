# What TikTok, Reels and Shorts cover

Studied on 2026-12-25. All in px of a frame of 1080x1920. The numbers live in `vectorframes/platforms.py`; this page says where they come from.

| Source | Free from the top | Free until | Left | Right | Buttons |
|---|---|---|---|---|---|
| TikTok, template "In-Feed" of its [ad specifications](https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads) | 240 | 1260 | 120 | 960 | right of 780, under 840 |
| Instagram Reels, [Meta Ads Guide](https://www.facebook.com/business/ads-guide/update/video/instagram-reels): 14 % above, 35 % below, 6 % each side | 269 | 1248 | 65 | 1015 | not said |
| YouTube Shorts, [Google](https://business.google.com/us/ad-solutions/youtube-ads/shorts-ads/): 10 % above, 25 % below, 10 % at the right | 192 | 1440 | 0 | 972 | within the right |
| YouTube, any vertical ad, [overlay](https://services.google.com/fh/files/misc/youtubesafezoneoverlay_vertical_final.png) linked from [Google Ads Help](https://support.google.com/google-ads/answer/13547298) | 288 | 1248 | 48 | 888 | within the right |
| **`SAFE` and `RAIL`: free in the three** | **288** | **1248** | **120** | **960** | **right of 780, under 840** |

How they were read: the TikTok and Google files were downloaded and their transparent part measured pixel by pixel (TikTok's is 2880x5120, with its own figures printed for 720x1280: 160, 440, 80, 120, 720). Meta and the Shorts page give percentages in their text.

## What to know before changing a number
- **They are figures for ads.** None of the three publishes a zone for ordinary videos. An ad has a button more, so its texts reach higher: respecting these leaves room in an ordinary video. How much room was not measured on a phone.
- **The right limit of 888 is not used.** It belongs to the overlay for every format of YouTube at once; the page about Shorts says 10 %. With 960 the upper half stays symmetric.
- **The description grows with its lines.** In TikTok's older template (2021, 540x960, with a product link) one line starts the forbidden part at y 1108 and four at y 906. For an ad with a product link, that is the limit. For a normal post, keep the description short.
- **Sides.** TikTok marks 120 px at each side as what may be cut on some devices; Meta says the same of phones taller than 9:16.
- Blogs repeat other figures for ordinary posts (320, 380 or 420 px below) without a source, and they disagree with each other. They were not used.

## In the tool
`hidden(box)` says what would cover a box. It is used by `layout.py` (every text of a video with scenes), by `Pulse.covered` (signs, names, balloons, cards, and numbers written among pixels) and by the captions, which also centre themselves in what is free beside the buttons. `python -m vectorframes safe` draws the interfaces; they are drawings of ours of the usual places, not captures, and the red and green come from the table.
Only texts are measured. A face or an object under the buttons has to be seen by whoever looks at the image.
