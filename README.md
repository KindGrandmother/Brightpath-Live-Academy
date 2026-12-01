# Brightpath Live Academy

The website of Brightpath Live Academy, a tutor agency on [Telureo](https://telureo.com): expert tutors teaching free, live, practical lectures.

Live at https://kindgrandmother.github.io/Brightpath-Live-Academy/, served by GitHub Pages from `main`.

## Pages

| Page | Folder |
|---|---|
| Home | `index.html` |
| Tutors, and one page per tutor | `tutors/` |
| Lectures, and one page per lecture | `lectures/` |
| Watch (subject channels, how a lecture works) | `watch/` |
| Teach with us | `teach/` |
| FAQ | `faq/` |

## Adding a tutor or a lecture

The pages are built from `data.json` by `build.py` (Python 3, nothing to install).

1. Add the tutor to `tutors`, or the lecture to `lectures`, in `data.json`. A lecture's `tutor` is the tutor's `slug`. Its `status` is `upcoming`, `live` or `ended`; give `starts_at` for an upcoming lecture and `ended_at` for one that has ended (UTC, like `2026-12-01T16:15:08Z`), and `youtube_id` once Telureo shows the YouTube link.
2. Run `python3 build.py`.
3. Commit and push. The site updates within a minute or two.

Styles are in `assets/style.css`.
