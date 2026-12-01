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
from html import escape as E

ROOT = pathlib.Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
TUTORS = {t["slug"]: t for t in DATA["tutors"]}
LECTURES = sorted(DATA["lectures"], key=lambda l: l.get("ended_at") or l.get("starts_at") or "", reverse=True)
EXT = 'target="_blank" rel="noopener"'

NAV = [("", "Home"), ("tutors/", "Tutors"), ("lectures/", "Lectures"), ("watch/", "Watch"),
       ("teach/", "Teach"), ("faq/", "FAQ")]

CHANNELS = [
    ("K–12 Academics", "TelureoK12"), ("Test Prep", "TelureoTestPrep"), ("Languages", "TelureoLanguages"),
    ("Tech & Coding", "TelureoTech"), ("University & Professional", "TelureoUniversity"),
    ("Creative Arts", "TelureoArts"), ("Career & Professional Skills", "TelureoCareers"),
    ("Personal Finance & Investing", "TelureoFinance"), ("Health & Wellness", "TelureoHealth"),
    ("Hobbies & Lifestyle", "TelureoHobbies"), ("Other Topics", "TelureoOther"),
]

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


# ---------- small helpers ----------

def when(l: dict) -> str:
    if l.get("ended_at"):
        t = datetime.fromisoformat(l["ended_at"].replace("Z", "+00:00"))
        return f"{t:%B} {t.day}, {t.year}"
    if l.get("starts_at"):
        t = datetime.fromisoformat(l["starts_at"].replace("Z", "+00:00"))
        return f"{t:%B} {t.day}, {t.year} · {t:%H:%M} UTC"
    return ""


def badge(l: dict) -> str:
    return {"ended": '<span class="badge">Recording</span>',
            "upcoming": '<span class="badge upcoming">Upcoming</span>',
            "live": '<span class="badge live">Live now</span>'}.get(l.get("status"), "")


def avatar(t: dict, up: str, cls: str = "avatar") -> str:
    if t.get("photo"):
        return f'<img class="{cls}" src="{up}{E(t["photo"])}" alt="{E(t["name"])}" width="160" height="160">'
    return f'<div class="{cls} initials" aria-hidden="true">{E(t["initials"])}</div>'


def youtube(l: dict) -> str | None:
    return f'https://www.youtube.com/watch?v={l["youtube_id"]}' if l.get("youtube_id") else None


def page(path: str, title: str, description: str, body: str) -> None:
    """Write one page. `path` is its folder relative to the site root ("" for the home page)."""
    up = "../" * path.count("/")
    current = path.split("/")[0] + "/" if path else ""
    links = "".join(f'<li><a href="{up}{h}"{" aria-current=\"page\"" if h == current else ""}>{label}</a></li>'
                    for h, label in NAV)
    full = f"{title} · {SITE['name']}" if path else f"{SITE['name']} · Free live lectures from expert tutors"
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{E(full)}</title>
  <meta name="description" content="{E(description)}">
  <meta property="og:title" content="{E(title or SITE['name'])}">
  <meta property="og:description" content="{E(description)}">
  <meta property="og:image" content="{SITE['url']}assets/og-image.png">
  <meta property="og:url" content="{SITE['url']}{path}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#061633">
  <link rel="icon" type="image/png" href="{up}assets/favicon.png">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;1,9..144,400;1,9..144,500&family=Inter:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap">
      <a class="brand" href="{up or './'}"><img src="{up}assets/logo.png" alt="" width="38" height="38">{E(SITE['name'])}</a>
      <nav class="nav" aria-label="Main"><ul>{links}</ul></nav>
      <details class="menu"><summary>Menu</summary><ul>{links}</ul></details>
      <a class="btn btn-gold btn-sm" href="{up}teach/">Teach with us</a>
    </div>
  </header>
  <main id="main">
{body}
  </main>
  <footer>
    <div class="wrap">
      <div class="foot-grid">
        <div>
          <a class="brand" href="{up or './'}"><img src="{up}assets/logo.png" alt="" width="38" height="38">{E(SITE['name'])}</a>
          <p>{E(SITE['description'])}</p>
        </div>
        <div>
          <h4>Learn</h4>
          <ul><li><a href="{up}lectures/">Lectures</a></li><li><a href="{up}tutors/">Tutors</a></li><li><a href="{up}watch/">How to watch</a></li><li><a href="{up}faq/">FAQ</a></li></ul>
        </div>
        <div>
          <h4>Teach</h4>
          <ul><li><a href="{up}teach/">Teach with us</a></li><li><a href="{SITE['telureo_url']}" {EXT}>Our page on Telureo</a></li><li><a href="https://telureo.com/calendar" {EXT}>Telureo calendar</a></li></ul>
        </div>
      </div>
      <div class="legal">An independent tutor agency on <a href="https://telureo.com" {EXT}>Telureo</a>. © 2026 {E(SITE['name'])}.</div>
    </div>
  </footer>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def page_hero(crumbs: list[tuple[str, str | None]], title: str, lead: str = "") -> str:
    trail = '<span>/</span>'.join(f'<a href="{h}">{E(n)}</a>' if h else E(n) for n, h in crumbs)
    lead = f'<p class="lead">{lead}</p>' if lead else ""
    return f"""    <section class="page-hero">
      <div class="wrap">
        <div class="crumbs">{trail}</div>
        <h1>{title}</h1>
        {lead}
      </div>
    </section>"""


def lecture_card(l: dict, up: str) -> str:
    t = TUTORS[l["tutor"]]
    style = f' style="background-image:url(\'{up}{E(l["cover"])}\')"' if l.get("cover") else ""
    return f"""<a class="card" href="{up}lectures/{l['slug']}/">
          <div class="cover"{style}>{badge(l)}<span class="play-sm" aria-hidden="true"></span></div>
          <div class="card-body">
            <div class="meta">{E(l['channel'])}</div>
            <h3>{E(l['title'])}</h3>
            <div class="sub">{E(t['name'])} · {E(when(l))} · {l['length_min']} min</div>
            <span class="arrow-link">Open lecture</span>
          </div>
        </a>"""


def tutor_card(t: dict, up: str) -> str:
    n = sum(1 for l in LECTURES if l["tutor"] == t["slug"])
    return f"""<a class="card tutor-card" href="{up}tutors/{t['slug']}/">
          <div class="card-body">
            {avatar(t, up)}
            <div class="info">
              <div class="meta">{E(t['subject'])}</div>
              <h3>{E(t['name'])}</h3>
              <div class="sub">{E(t['summary'])}</div>
              <ul class="tags"><li>{E(t['language'])}</li><li>{n} lecture{'' if n == 1 else 's'}</li></ul>
              <span class="arrow-link">View profile</span>
            </div>
          </div>
        </a>"""


def cta_band(up: str) -> str:
    return f"""    <section class="cta-band">
      <div class="wrap">
        <h2>Find your path. <em>Learn it live.</em></h2>
        <p>Join a free lecture, or bring your teaching to learners around the world.</p>
        <div class="actions">
          <a class="btn btn-gold" href="{up}lectures/">See our lectures</a>
          <a class="btn btn-light" href="{up}teach/">Teach with us</a>
        </div>
      </div>
    </section>"""


# ---------- pages ----------

def build_home() -> None:
    hero_bg = f'<div class="hero-bg" style="background-image:url(\'{E(SITE["hero_image"])}\')"></div>' if SITE.get("hero_image") else ""
    featured = next(iter(TUTORS.values()), None)
    spotlight = ""
    if featured:
        photo = (f'<img src="{E(featured["photo"])}" alt="{E(featured["name"])}" width="420" height="420">'
                 if featured.get("photo") else avatar(featured, ""))
        spotlight = f"""    <section class="block white">
      <div class="wrap spotlight">
        <div class="spot-photo">{photo}</div>
        <div>
          <div class="kicker">Tutor spotlight</div>
          <blockquote>{E(featured.get('quote') or featured['summary'])}</blockquote>
          <div class="byline"><b>{E(featured['name'])}</b><span>{E(featured['subject'])} · {E(featured['language'])} · {E(featured['level'])}</span></div>
          <div class="actions">
            <a class="btn btn-navy" href="tutors/{featured['slug']}/">Meet {E(featured['name'].split()[0])}</a>
            <a class="btn btn-line" href="tutors/">All tutors</a>
          </div>
        </div>
      </div>
    </section>"""
    lectures = "\n        ".join(lecture_card(l, "") for l in LECTURES[:3])
    body = f"""    <section class="hero">
      {hero_bg}
      <div class="wrap">
        <div class="eyebrow">Free live lectures</div>
        <h1>Learn live from <em>great teachers</em>, free.</h1>
        <p class="lead">{E(SITE['description'])}</p>
        <div class="actions">
          <a class="btn btn-gold" href="lectures/">See our lectures</a>
          <a class="btn btn-light" href="teach/">Become a tutor</a>
        </div>
        <div class="stats">
          <div class="stat"><b>Free</b><span>for every learner</span></div>
          <div class="stat"><b>Live</b><span>ask questions in real time</span></div>
          <div class="stat"><b>Worldwide</b><span>watch from anywhere</span></div>
        </div>
      </div>
    </section>

    <section class="block">
      <div class="wrap">
        <div class="intro">
          <div class="kicker">Why Brightpath</div>
          <h2>Teaching that people stay for</h2>
          <p>We're an agency of tutors on Telureo, a platform for free live education. We find great teachers and help them teach lectures people choose to watch, and keep watching.</p>
        </div>
        <div class="features">
          <div class="feature"><div class="num">01</div><h3>Expert tutors</h3><p>Every tutor is chosen for real knowledge of their subject and a clear, engaging way of explaining it.</p></div>
          <div class="feature"><div class="num">02</div><h3>Truly live</h3><p>Every lecture is taught live. Ask in the chat and get answers from the tutor while the lesson happens.</p></div>
          <div class="feature"><div class="num">03</div><h3>Practical lessons</h3><p>Focused lessons you can use right away, from exam preparation and languages to careers and trading.</p></div>
        </div>
      </div>
    </section>

{spotlight}

    <section class="block">
      <div class="wrap">
        <div class="head-row">
          <div class="intro"><div class="kicker">Lectures</div><h2>Latest from our tutors</h2></div>
          <a class="arrow-link" href="lectures/">All lectures</a>
        </div>
        <div class="grid">
        {lectures}
        </div>
      </div>
    </section>

{cta_band("")}"""
    page("", "", SITE["description"], body)


def build_tutors() -> None:
    cards = "\n        ".join(tutor_card(t, "../") for t in TUTORS.values())
    body = page_hero([("Home", "../"), ("Tutors", None)], "Our tutors",
                     "People who know their subject, and teach it live and free.") + f"""
    <section class="block tight">
      <div class="wrap"><div class="grid">
        {cards}
      </div></div>
    </section>
{cta_band("../")}"""
    page("tutors/", "Our tutors", f"Meet the tutors of {SITE['name']}.", body)

    for t in TUTORS.values():
        up = "../../"
        mine = [l for l in LECTURES if l["tutor"] == t["slug"]]
        lectures = "\n          ".join(lecture_card(l, up) for l in mine) or "<p>No lectures yet. Check back soon.</p>"
        bio = "\n          ".join(f"<p>{E(p)}</p>" for p in t["bio"])
        linkedin = f'<a class="btn btn-light btn-sm" href="{E(t["linkedin"])}" {EXT}>LinkedIn</a>' if t.get("linkedin") else ""
        body = f"""    <section class="page-hero profile-hero">
      <div class="wrap">
        {avatar(t, up)}
        <div>
          <div class="crumbs"><a href="{up}">Home</a><span>/</span><a href="../">Tutors</a><span>/</span>{E(t['name'])}</div>
          <div class="role">{E(t['subject'])} tutor</div>
          <h1>{E(t['name'])}</h1>
          <div class="actions">
            <a class="btn btn-gold btn-sm" href="{E(t['telureo_url'])}" {EXT}>Profile on Telureo</a>
            {linkedin}
          </div>
        </div>
      </div>
    </section>
    <section class="block">
      <div class="wrap two-col">
        <div>
          <div class="kicker">About {E(t['name'].split()[0])}</div>
          <div class="prose">
          {bio}
          </div>
        </div>
        <aside class="panel">
          <h3>At a glance</h3>
          <dl class="facts">
            <dt>Teaches</dt><dd>{E(t['subject'])}</dd>
            <dt>Language</dt><dd>{E(t['language'])}</dd>
            <dt>Level</dt><dd>{E(t['level'])}</dd>
            <dt>Lectures</dt><dd>{len(mine)}</dd>
          </dl>
        </aside>
      </div>
    </section>
    <section class="block white">
      <div class="wrap">
        <div class="intro"><div class="kicker">Lectures</div><h2>Lectures by {E(t['name'].split()[0])}</h2></div>
        <div class="grid">
          {lectures}
        </div>
      </div>
    </section>"""
        page(f"tutors/{t['slug']}/", t["name"], f"{t['name']}, {t['subject']} tutor at {SITE['name']}. {t['summary']}", body)


def build_lectures() -> None:
    cards = "\n        ".join(lecture_card(l, "../") for l in LECTURES) or "<p>No lectures yet.</p>"
    body = page_hero([("Home", "../"), ("Lectures", None)], "Lectures",
                     "Every lecture is taught live on YouTube and free to watch. Recordings stay on YouTube afterwards.") + f"""
    <section class="block tight">
      <div class="wrap">
        <div class="grid">
        {cards}
        </div>
      </div>
    </section>
{cta_band("../")}"""
    page("lectures/", "Lectures", f"Free live lectures by the tutors of {SITE['name']}.", body)

    for l in LECTURES:
        up = "../../"
        t = TUTORS[l["tutor"]]
        url = youtube(l)
        style = f' style="background-image:url(\'{up}{E(l["cover"])}\')"' if l.get("cover") else ""
        # Telureo turns off playback on other websites, so the player opens the recording on YouTube.
        label = "Watch the recording on YouTube" if l["status"] == "ended" else "Watch on YouTube"
        player = (f'<a class="player" href="{url}" {EXT}{style}>{badge(l)}<div class="center">'
                  f'<span class="play" aria-hidden="true"></span><span class="label">{label} ↗</span></div></a>'
                  if url else f'<div class="player"{style}>{badge(l)}</div>')
        note = f'<p class="note">{E(l["disclaimer"])}</p>' if l.get("disclaimer") else ""
        watch = f'<a class="btn btn-gold" href="{url}" {EXT}>Watch</a>' if url else ""
        body = page_hero([("Home", up), ("Lectures", "../"), (l["title"], None)], E(l["title"]),
                         f"{E(t['name'])} · {E(when(l))}") + f"""
    <section class="block">
      <div class="wrap two-col">
        <div>
          {player}
          <div class="lecture-body">
            <div class="kicker">About this lecture</div>
            <h2>{E(l['description'])}</h2>
            {note}
          </div>
        </div>
        <aside>
          <div class="panel">
            <h3>Details</h3>
            <dl class="facts">
              <dt>Status</dt><dd>{"Recording" if l["status"] == "ended" else E(l["status"].title())}</dd>
              <dt>Date</dt><dd>{E(when(l))}</dd>
              <dt>Length</dt><dd>{l['length_min']} minutes</dd>
              <dt>Channel</dt><dd><a href="{E(l['channel_url'])}" {EXT}>{E(l['channel'])}</a></dd>
              <dt>Language</dt><dd>{E(l['language'])}</dd>
              <dt>Level</dt><dd>{E(l['level'])}</dd>
            </dl>
            <div class="actions">{watch}<a class="btn btn-line" href="{E(l['telureo_url'])}" {EXT}>Telureo</a></div>
          </div>
          <div class="panel">
            <h3>Your tutor</h3>
            <div class="mini-tutor">{avatar(t, up)}<div><b>{E(t['name'])}</b><span>{E(t['subject'])} · {E(t['language'])}</span></div></div>
            <p style="color:var(--muted);font-size:15px">{E(t['summary'])}</p>
            <a class="arrow-link" href="{up}tutors/{t['slug']}/">View profile</a>
          </div>
        </aside>
      </div>
    </section>"""
        page(f"lectures/{l['slug']}/", l["title"], f"{l['title']}, a free live lecture by {t['name']}. {l['description']}", body)


def build_watch() -> None:
    channels = "\n          ".join(f'<a class="channel" href="https://www.youtube.com/@{h}" {EXT}>{E(n)} <span>YouTube ↗</span></a>'
                                   for n, h in CHANNELS)
    body = page_hero([("Home", "../"), ("Watch", None)], "Watch free, live, on YouTube",
                     "Our lectures stream live on Telureo's YouTube channels. Watching is free, and joining the chat only needs a YouTube account.") + f"""
    <section class="block">
      <div class="wrap">
        <div class="intro"><div class="kicker">Subject channels</div><h2>Subscribe to what you love</h2><p>Follow a channel, and you'll know when a lecture goes live. See every upcoming lecture on the <a href="https://telureo.com/calendar" {EXT}>Telureo calendar</a>.</p></div>
        <div class="channels">
          {channels}
        </div>
      </div>
    </section>
    <section class="block dark">
      <div class="wrap">
        <div class="intro"><div class="kicker">How it works</div><h2>From booking to the last question</h2></div>
        <ol class="steps">
          <li><h3>Booked</h3><p>The tutor books a lecture of 10 to 120 minutes on a subject channel, with a clear title.</p></li>
          <li><h3>Announced</h3><p>It appears on the Telureo calendar and the channel, so learners can plan to join.</p></li>
          <li><h3>Live</h3><p>At the start time the tutor goes live on YouTube and teaches the whole lesson.</p></li>
          <li><h3>Questions</h3><p>Learners ask in the live chat, and the tutor answers as the lesson goes.</p></li>
        </ol>
      </div>
    </section>"""
    page("watch/", "Watch", "How to watch free live lectures from our tutors on YouTube.", body)


def build_teach() -> None:
    body = page_hero([("Home", "../"), ("Teach", None)], "Teach with Brightpath",
                     "Love explaining your subject? Teach free live lectures from home, on your own schedule, and reach learners around the world.") + f"""
    <section class="block">
      <div class="wrap two-col" style="grid-template-columns:1fr 440px">
        <div>
          <div class="kicker">Who we look for</div>
          <h2 style="margin-bottom:28px">Great teachers, in any subject</h2>
          <ul class="checks">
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
            <li>Sign up as a tutor on <a href="https://telureo.com" {EXT}>telureo.com</a> and complete your profile.</li>
            <li>Find <b>{E(SITE['name'])}</b> and ask to join.</li>
            <li>We review your request within 7 days.</li>
            <li>Once approved, we plan your first lecture together.</li>
          </ol>
          <a class="btn btn-gold" href="{SITE['telureo_url']}" {EXT}>Our page on Telureo</a>
        </div>
      </div>
    </section>
    <section class="block dark">
      <div class="wrap">
        <div class="intro"><div class="kicker">What teaching looks like</div><h2>No channel of your own needed</h2><p>Lectures stream on Telureo's channels, and Telureo sets up the broadcast for you.</p></div>
        <ol class="steps">
          <li><h3>Book</h3><p>Pick a subject channel, a date and a length of 10 to 120 minutes.</p></li>
          <li><h3>Go live</h3><p>Teach from your own computer with Telureo Studio or OBS.</p></li>
          <li><h3>Engage</h3><p>Answer learners' questions in the live chat as you teach.</p></li>
          <li><h3>Grow</h3><p>We help you promote each lecture and improve from one to the next.</p></li>
        </ol>
      </div>
    </section>"""
    page("teach/", "Teach with us", f"Become a tutor with {SITE['name']}: teach free live lectures from home.", body)


def build_faq() -> None:
    items = "\n          ".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ)
    body = page_hero([("Home", "../"), ("FAQ", None)], "Questions, answered", "The short answers, for learners and tutors.") + f"""
    <section class="block">
      <div class="wrap">
        <div class="faq">
          {items}
        </div>
      </div>
    </section>
{cta_band("../")}"""
    page("faq/", "FAQ", f"Questions and answers about {SITE['name']}.", body)


if __name__ == "__main__":
    for old in ("tutors", "lectures"):  # rebuilt from data.json, so removed entries disappear
        shutil.rmtree(ROOT / old, ignore_errors=True)
    build_home()
    build_tutors()
    build_lectures()
    build_watch()
    build_teach()
    build_faq()
    print("Built:", ", ".join(sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("index.html"))))
