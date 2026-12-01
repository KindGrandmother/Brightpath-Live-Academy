#!/usr/bin/env python3
"""Builds the Brightpath Live Academy website from data.json.

    python3 build.py

Writes plain HTML pages (index.html, tutors/, lectures/, watch/, teach/, faq/). To add a tutor or a lecture, add
it to data.json and run this again, then commit and push. Needs only Python 3.
"""
import json
import pathlib
import shutil
from datetime import datetime
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
TUTORS = {t["slug"]: t for t in DATA["tutors"]}
LECTURES = sorted(DATA["lectures"], key=lambda l: l.get("ended_at") or l.get("starts_at") or "", reverse=True)

NAV = [("", "Home"), ("tutors/", "Tutors"), ("lectures/", "Lectures"), ("watch/", "Watch"),
       ("teach/", "Teach"), ("faq/", "FAQ")]

CHANNELS = [
    ("K–12 Academics", "TelureoK12"), ("Test Prep", "TelureoTestPrep"), ("Languages", "TelureoLanguages"),
    ("Tech & Coding", "TelureoTech"), ("University & Professional", "TelureoUniversity"),
    ("Creative Arts", "TelureoArts"), ("Career & Professional Skills", "TelureoCareers"),
    ("Personal Finance & Investing", "TelureoFinance"), ("Health & Wellness", "TelureoHealth"),
    ("Hobbies & Lifestyle", "TelureoHobbies"), ("Other Topics", "TelureoOther"),
]

ICONS = {
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
    "screen": '<rect x="3" y="5" width="18" height="12" rx="2"/><path d="M10 9l4 2-4 2z"/><path d="M8 21h8"/>',
    "arrow": '<path d="M4 12h16"/><path d="M12 4l8 8-8 8"/>',
}

E = escape
EXT = 'target="_blank" rel="noopener"'


def when(lecture: dict) -> str:
    if lecture.get("ended_at"):
        t = datetime.fromisoformat(lecture["ended_at"].replace("Z", "+00:00"))
        return f"Taught {t:%B} {t.day}, {t.year}"
    if lecture.get("starts_at"):
        t = datetime.fromisoformat(lecture["starts_at"].replace("Z", "+00:00"))
        return f"{t:%B} {t.day}, {t.year} · {t:%H:%M} UTC"
    return ""


def badge(lecture: dict) -> str:
    return {"ended": '<span class="badge">Recording</span>',
            "upcoming": '<span class="badge upcoming">Upcoming</span>',
            "live": '<span class="badge live">Live now</span>'}.get(lecture.get("status"), "")


def icon(name: str) -> str:
    return f'<div class="icon" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[name]}</svg></div>'


def page(path: str, title: str, description: str, body: str) -> None:
    """Write one page. `path` is its folder relative to the site root ("" for the home page)."""
    depth = path.count("/")
    up = "../" * depth
    current = path.split("/")[0] + "/" if path else ""
    nav = "".join(
        f'<li><a href="{up}{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a></li>'
        for href, label in NAV)
    foot_nav = " · ".join(f'<a href="{up}{href}">{label}</a>' for href, label in NAV[1:])
    full_title = f"{title} · {SITE['name']}" if path else f"{SITE['name']} · Free live lectures from expert tutors"
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{E(full_title)}</title>
  <meta name="description" content="{E(description)}">
  <meta property="og:title" content="{E(title)}">
  <meta property="og:description" content="{E(description)}">
  <meta property="og:image" content="{SITE['url']}assets/og-image.png">
  <meta property="og:url" content="{SITE['url']}{path}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#00285a">
  <link rel="icon" type="image/png" href="{up}assets/favicon.png">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site">
    <div class="wrap bar">
      <a class="brand" href="{up or './'}" aria-label="{E(SITE['name'])} home">
        <img src="{up}assets/logo.png" alt="" width="40" height="40">
        <span>{E(SITE['name'])}</span>
      </a>
      <nav class="main" aria-label="Main"><ul>{nav}</ul></nav>
      <a class="btn btn-navy" href="{up}teach/">Teach with us</a>
    </div>
  </header>
  <main id="main">
{body}
  </main>
  <footer>
    <div class="wrap foot">
      <a class="brand" href="{up or './'}"><img src="{up}assets/logo.png" alt="" width="32" height="32"><span>{E(SITE['name'])}</span></a>
      <p style="margin:0">{foot_nav}</p>
      <p style="margin:0">An independent tutor agency on <a href="https://telureo.com" {EXT}>Telureo</a>. © 2026 {E(SITE['name'])}.</p>
    </div>
  </footer>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def page_hero(crumbs: str, title: str, lead: str) -> str:
    return f"""    <section class="page-hero">
      <div class="wrap">
        <div class="crumbs">{crumbs}</div>
        <h1>{title}</h1>
        <p class="lead">{lead}</p>
      </div>
    </section>"""


def tutor_card(t: dict, up: str) -> str:
    count = sum(1 for l in LECTURES if l["tutor"] == t["slug"])
    return f"""<a class="tcard" href="{up}tutors/{t['slug']}/">
          <div class="who"><div class="avatar" aria-hidden="true">{E(t['initials'])}</div>
            <div><h3>{E(t['name'])}</h3><div class="meta" style="color:var(--muted);font-size:14px">{E(t['subject'])} · {E(t['language'])}</div></div></div>
          <p>{E(t['summary'])}</p>
          <ul class="chips"><li>{E(t['subject'])}</li><li class="plain">{E(t['level'])}</li><li class="plain">{count} lecture{'' if count == 1 else 's'}</li></ul>
          <span class="more">View profile →</span>
        </a>"""


def lecture_card(l: dict, up: str) -> str:
    t = TUTORS[l["tutor"]]
    thumb = (f'<div class="cover"><img src="{up}assets/logo.png" alt="" width="64" height="64">'
             f'<span>{E(l["channel"])}</span></div>')
    return f"""<a class="lcard" href="{up}lectures/{l['slug']}/">
          <div class="thumb">{thumb}{badge(l)}</div>
          <div class="body">
            <ul class="chips"><li class="plain">{l['length_min']} min</li><li class="plain">{E(l['language'])}</li></ul>
            <h3>{E(l['title'])}</h3>
            <div class="meta">{E(t['name'])} · {E(when(l))}</div>
            <span class="more">Open lecture →</span>
          </div>
        </a>"""


def build_home() -> None:
    tutors = "\n        ".join(tutor_card(t, "") for t in TUTORS.values())
    lectures = "\n        ".join(lecture_card(l, "") for l in LECTURES[:3])
    body = f"""    <section class="hero" id="top">
      <div class="wrap hero-grid">
        <div>
          <span class="eyebrow">Free live lectures</span>
          <h1>Learn live from <span class="hl">great teachers</span>, free.</h1>
          <p class="lead">{E(SITE['description'])}</p>
          <div class="cta">
            <a class="btn btn-gold" href="lectures/">See our lectures</a>
            <a class="btn btn-ghost" href="teach/">Become a tutor</a>
          </div>
          <div class="facts">
            <div class="fact"><b>Free</b><span>for every learner</span></div>
            <div class="fact"><b>Live</b><span>ask questions in real time</span></div>
            <div class="fact"><b>Worldwide</b><span>watch from anywhere</span></div>
          </div>
        </div>
        <div class="hero-art">
          <img src="assets/logo.png" alt="{E(SITE['name'])} logo: a rising sun over an open book, with a path running through its pages" width="512" height="512">
        </div>
      </div>
    </section>

    <section class="alt">
      <div class="wrap">
        <h2>Teaching that people stay for</h2>
        <p class="sub">{E(SITE['name'])} is an agency of tutors on Telureo, a platform for free live education. We find great teachers and help them teach lectures people choose to watch, and keep watching.</p>
        <div class="cards">
          <div class="card">{icon("person")}<h3>Expert tutors</h3><p>Every tutor is chosen for real knowledge of their subject and a clear, engaging way of explaining it.</p></div>
          <div class="card">{icon("screen")}<h3>Truly live</h3><p>Every lecture is taught live. Ask questions in the chat and get answers from the tutor while the lesson is happening.</p></div>
          <div class="card">{icon("arrow")}<h3>Practical lessons</h3><p>Focused lessons you can use right away, from exam preparation and languages to career skills and trading.</p></div>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="section-head"><h2>Meet our tutors</h2><a href="tutors/">All tutors →</a></div>
        <div class="grid-2">
        {tutors}
        </div>
      </div>
    </section>

    <section class="alt">
      <div class="wrap">
        <div class="section-head"><h2>Latest lectures</h2><a href="lectures/">All lectures →</a></div>
        <div class="grid-2">
        {lectures}
        </div>
      </div>
    </section>

    <section class="band">
      <div class="wrap">
        <h2>Find your path. Learn it live.</h2>
        <p class="sub" style="margin-left:auto;margin-right:auto">Join a free lecture, or bring your teaching to learners around the world.</p>
        <div class="cta">
          <a class="btn btn-gold" href="watch/">How to watch</a>
          <a class="btn btn-navy" href="teach/">Teach with us</a>
        </div>
      </div>
    </section>"""
    page("", SITE["name"], SITE["description"], body)


def build_tutors() -> None:
    cards = "\n        ".join(tutor_card(t, "../") for t in TUTORS.values())
    body = page_hero('<a href="../">Home</a> / Tutors', "Our tutors",
                     "People who know their subject, and teach it live and free.") + f"""
    <section>
      <div class="wrap">
        <div class="grid-2">
        {cards}
        </div>
      </div>
    </section>"""
    page("tutors/", "Our tutors", f"Meet the tutors of {SITE['name']}.", body)

    for t in TUTORS.values():
        mine = [l for l in LECTURES if l["tutor"] == t["slug"]]
        lectures = ("\n        ".join(lecture_card(l, "../../") for l in mine)
                    or '<div class="empty">No lectures yet. Check back soon.</div>')
        bio = "\n          ".join(f"<p>{E(p)}</p>" for p in t["bio"])
        links = f'<a class="btn btn-gold" href="{E(t["telureo_url"])}" {EXT}>Profile on Telureo</a>'
        if t.get("linkedin"):
            links += f'\n          <a class="btn btn-ghost" href="{E(t["linkedin"])}" {EXT}>LinkedIn</a>'
        body = f"""    <section class="page-hero">
      <div class="wrap"><div class="crumbs"><a href="../../">Home</a> / <a href="../">Tutors</a> / {E(t['name'])}</div></div>
    </section>
    <section>
      <div class="wrap profile">
        <aside class="side">
          <div class="avatar lg" aria-hidden="true">{E(t['initials'])}</div>
          <h2>{E(t['name'])}</h2>
          <div style="color:var(--muted)">{E(t['subject'])} tutor</div>
          <ul class="chips"><li>{E(t['subject'])}</li><li class="plain">{E(t['language'])}</li></ul>
          {links}
        </aside>
        <div class="prose">
          <h2 style="margin-top:0">About {E(t['name'].split()[0])}</h2>
          {bio}
          <h2>At a glance</h2>
          <dl class="facts-list">
            <dt>Teaches</dt><dd>{E(t['subject'])}</dd>
            <dt>Language</dt><dd>{E(t['language'])}</dd>
            <dt>Level</dt><dd>{E(t['level'])}</dd>
            <dt>Lectures</dt><dd>{len(mine)}</dd>
          </dl>
          <h2>Lectures</h2>
          <div class="grid-2">
        {lectures}
          </div>
        </div>
      </div>
    </section>"""
        page(f"tutors/{t['slug']}/", t["name"], f"{t['name']}, {t['subject']} tutor at {SITE['name']}. {t['summary']}",
             body)


def build_lectures() -> None:
    cards = "\n        ".join(lecture_card(l, "../") for l in LECTURES) or '<div class="empty">No lectures yet.</div>'
    body = page_hero('<a href="../">Home</a> / Lectures', "Lectures",
                     "Every lecture is taught live on YouTube, and free to watch. Recordings stay on YouTube "
                     "after the lecture.") + f"""
    <section>
      <div class="wrap">
        <div class="grid-2">
        {cards}
        </div>
        <p class="note">For every upcoming lecture across Telureo, see the <a href="https://telureo.com/calendar" {EXT}>Telureo calendar</a>.</p>
      </div>
    </section>"""
    page("lectures/", "Lectures", f"Free live lectures by the tutors of {SITE['name']}.", body)

    for l in LECTURES:
        t = TUTORS[l["tutor"]]
        # Telureo turns off playback on other websites, so the recording opens on YouTube instead of in a player.
        label = "Watch the recording on YouTube" if l["status"] == "ended" else "Watch on YouTube"
        video = (f'<a class="video poster" href="https://www.youtube.com/watch?v={l["youtube_id"]}" {EXT}>'
                 f'<img class="mark" src="../../assets/logo.png" alt="" width="72" height="72">'
                 f'<span class="play" aria-hidden="true"></span><span class="label">{label} ↗</span>'
                 f'<span class="ch">{E(l["channel"])}</span></a>'
                 if l.get("youtube_id") else "")
        watch = (f'<a class="btn btn-gold" href="https://www.youtube.com/watch?v={l["youtube_id"]}" {EXT}>'
                 f'{"Watch the recording" if l["status"] == "ended" else "Watch on YouTube"}</a>'
                 if l.get("youtube_id") else "")
        disclaimer = f'<p class="disclaimer">{E(l["disclaimer"])}</p>' if l.get("disclaimer") else ""
        body = f"""    <section class="page-hero">
      <div class="wrap">
        <div class="crumbs"><a href="../../">Home</a> / <a href="../">Lectures</a> / {E(l['title'])}</div>
        <h1>{E(l['title'])}</h1>
        <p class="lead">{E(t['name'])} · {E(when(l))}</p>
      </div>
    </section>
    <section>
      <div class="wrap lecture-grid">
        <div>
          {video}
          <div class="prose">
            <h2>About this lecture</h2>
            <p>{E(l['description'])}</p>
          </div>
          {disclaimer}
        </div>
        <aside>
          <div class="panel">
            <h3>Details</h3>
            <dl class="facts-list">
              <dt>Status</dt><dd>{"Ended, recording available" if l["status"] == "ended" else E(l["status"].title())}</dd>
              <dt>Date</dt><dd>{E(when(l))}</dd>
              <dt>Length</dt><dd>{l['length_min']} minutes</dd>
              <dt>Channel</dt><dd><a href="{E(l['channel_url'])}" {EXT}>{E(l['channel'])}</a></dd>
              <dt>Language</dt><dd>{E(l['language'])}</dd>
              <dt>Level</dt><dd>{E(l['level'])}</dd>
            </dl>
            <div class="cta" style="margin-top:20px">
              {watch}
              <a class="btn btn-ghost" href="{E(l['telureo_url'])}" {EXT}>On Telureo</a>
            </div>
          </div>
          <div class="panel">
            <h3>Your tutor</h3>
            <div class="who" style="display:flex;gap:14px;align-items:center;margin-bottom:12px">
              <div class="avatar" aria-hidden="true">{E(t['initials'])}</div>
              <div><b style="color:var(--navy)">{E(t['name'])}</b><br><span style="color:var(--muted);font-size:14px">{E(t['subject'])} · {E(t['language'])}</span></div>
            </div>
            <p style="color:var(--muted);margin:0 0 14px">{E(t['summary'])}</p>
            <a class="more" href="../../tutors/{t['slug']}/">View profile →</a>
          </div>
        </aside>
      </div>
    </section>"""
        page(f"lectures/{l['slug']}/", l["title"], f"{l['title']}, a free live lecture by {t['name']}. {l['description']}",
             body)


def build_watch() -> None:
    channels = "\n          ".join(
        f'<a class="channel" href="https://www.youtube.com/@{h}" {EXT}>{E(n)} <small>YouTube ↗</small></a>'
        for n, h in CHANNELS)
    body = page_hero('<a href="../">Home</a> / Watch', "Watch free, live, on YouTube",
                     "Our lectures stream live on Telureo's YouTube channels. Watching is free, and joining the "
                     "chat only needs a YouTube account.") + f"""
    <section>
      <div class="wrap">
        <h2>Subject channels</h2>
        <p class="sub">Subscribe to the subjects you like, and you'll know when a lecture goes live.</p>
        <div class="channels">
          {channels}
        </div>
        <p class="note">See every upcoming lecture on the <a href="https://telureo.com/calendar" {EXT}>Telureo calendar</a>, and our tutors on <a href="{SITE['telureo_url']}" {EXT}>our Telureo page</a>.</p>
      </div>
    </section>
    <section class="navy">
      <div class="wrap">
        <h2>How a lecture works</h2>
        <p class="sub">From booking to the last question, our tutors teach every lesson live.</p>
        <ol class="steps">
          <li><h3>Booked</h3><p>The tutor books a lecture of 10 to 120 minutes on a subject channel, with a clear title.</p></li>
          <li><h3>Announced</h3><p>It appears on the Telureo calendar and on the channel, so learners can plan to join.</p></li>
          <li><h3>Live</h3><p>At the start time the tutor goes live on YouTube and teaches the whole lesson.</p></li>
          <li><h3>Questions</h3><p>Learners ask in the live chat, and the tutor answers as the lesson goes.</p></li>
        </ol>
      </div>
    </section>"""
    page("watch/", "Watch", "How to watch free live lectures from our tutors on YouTube.", body)


def build_teach() -> None:
    body = page_hero('<a href="../">Home</a> / Teach', "Teach with Brightpath",
                     "Love explaining your subject? Teach free live lectures from home, on your own schedule, and "
                     "reach learners around the world. We help you plan, promote and grow your audience.") + f"""
    <section class="alt">
      <div class="wrap split">
        <div>
          <h2>What we look for</h2>
          <ul class="checklist">
            <li>Real expertise in your subject, and the experience to show it</li>
            <li>A clear, engaging way of speaking that keeps people watching</li>
            <li>A computer, webcam, microphone and stable internet</li>
            <li>A LinkedIn profile</li>
            <li>Comfort teaching live, in public, to learners aged 13 and up</li>
            <li>Reliability: you show up and teach the full lecture you booked</li>
          </ul>
        </div>
        <div class="join">
          <h3>How to join</h3>
          <ol>
            <li>Sign up as a tutor on <a href="https://telureo.com" {EXT} style="color:#fff">telureo.com</a>, and complete your profile with your subjects and LinkedIn.</li>
            <li>Find <b>{E(SITE['name'])}</b> and ask to join.</li>
            <li>We review your request. Requests stay open for 7 days.</li>
            <li>Once approved, we plan your first lecture together.</li>
          </ol>
          <div class="cta"><a class="btn btn-gold" href="{SITE['telureo_url']}" {EXT}>Our page on Telureo</a></div>
        </div>
      </div>
    </section>
    <section>
      <div class="wrap">
        <h2>What teaching looks like</h2>
        <p class="sub">You don't need your own YouTube channel. Lectures stream on Telureo's channels, and Telureo sets up the broadcast for you.</p>
        <div class="cards">
          <div class="card">{icon("screen")}<h3>Book</h3><p>Pick a subject channel, a date and a length of 10 to 120 minutes. Up to one lecture a day.</p></div>
          <div class="card">{icon("person")}<h3>Go live</h3><p>Teach from your own computer with Telureo Studio or OBS, and answer questions in the live chat.</p></div>
          <div class="card">{icon("arrow")}<h3>Grow</h3><p>We help you promote each lecture and improve from one lesson to the next.</p></div>
        </div>
      </div>
    </section>"""
    page("teach/", "Teach with us", f"Become a tutor with {SITE['name']}: teach free live lectures from home.", body)


FAQ = [
    ("Is it really free to watch?", "Yes. Every lecture is free and public on YouTube, for anyone aged 13 or older."),
    ("Do I need an account to watch?", "No. Anyone can watch. To ask questions in the live chat, you need a YouTube (Google) account."),
    ("Can I watch a lecture later?", "Recordings stay on YouTube, but the live lecture is where you can ask the tutor questions. Join live when you can."),
    ("What subjects do you teach?", "Our tutors teach across Telureo's subject channels, from K–12 and test prep to languages, coding, careers, finance, wellness and more."),
    ("I'm a tutor. Do I need my own YouTube channel?", "No. Lectures stream on Telureo's channels. You teach from your own computer using Telureo Studio or OBS, and Telureo sets up the broadcast for you."),
    ("How long are lectures, and how often can I teach?", "Lectures run 10 to 120 minutes, and each tutor can teach one lecture per day. Focused lessons of 30 to 60 minutes often work best."),
    ("What can't be taught?", "Telureo refuses harmful content and false promises, not subjects. Lectures must be live, original and free of advertising, hate, scams and dangerous advice."),
    ("Is a trading lecture financial advice?", "No. Our lectures are for education only. Trading carries a high risk of loss, so never risk money you can't afford to lose."),
]


def build_faq() -> None:
    items = "\n          ".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ)
    body = page_hero('<a href="../">Home</a> / FAQ', "Questions", "The short answers, for learners and tutors.") + f"""
    <section>
      <div class="wrap">
        <div class="faq">
          {items}
        </div>
      </div>
    </section>"""
    page("faq/", "FAQ", f"Questions and answers about {SITE['name']}.", body)



if __name__ == "__main__":
    for old in ("tutors", "lectures"):  # rebuilt from data.json, so removed entries disappear
        shutil.rmtree(ROOT / old, ignore_errors=True)
    build_tutors()
    build_lectures()
    build_watch()
    build_teach()
    build_faq()
    build_home()
    print("Built:", ", ".join(sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("index.html"))))
