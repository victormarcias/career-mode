# write-daily-post

Writes the user's daily social-media reflection post on the topic given as the
command's input (`/write-daily-post <topic>`; with none, it asks): one short
paragraph (about 90 words) in English with 3 to 5 hashtags, written as an
engineering lesson, an AI workflow experiment, an architecture note or a case
study from the user's own work, never a rant or a bare meme, shown in chat and
saved as `profile/daily-posts/daily-post-YYYYMMDD.txt`. Its first line is the
topic, and `log.csv` records whether each post went well. Below every post it
reminds that a link goes in the first comment, never in the post, and when there
is one it gives that comment ready to paste.

Then it asks whether to generate the image; if so, it makes it with the repo's
`generate_daily_image.py` (an image API, key in `.env`), saves it at 512×512
next to the post, shows the text again and copies it to `~/Downloads`. When the
API gives no image, it draws one itself as an SVG rendered to PNG; an image the
user calls wrong is discarded. It never posts anywhere. It touches
`profile/daily-posts/` and the image API. Instructions: [SKILL.md](SKILL.md).
