"""Generate the Next.js static routes from the editable lab profile."""
import re
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup

sources = ('profile', 'news', 'research', 'publications/journals',
           'publications/conferences', 'awards', 'projects', 'members/students',
           'teaching', 'footer')
doc = BeautifulSoup('\n'.join(Path(f'content/{key}.html').read_text()
                              for key in sources), 'html.parser')
sections = {s['id']: s for s in doc.select('section')}
css = '<style>' + Path('src/app/profile.css').read_text() + '</style>' + """
<style>
#profile .more{display:inline-block;font-weight:600;margin-top:.6rem}
#profile h2 a,#profile h3 a{color:inherit;text-decoration:none}
#profile h2 a:hover,#profile h3 a:hover{text-decoration:underline}
#profile article{border-top:1px solid var(--rule);padding:1rem 0;display:flex;gap:1rem;align-items:flex-start}
#profile article img{width:clamp(64px,18vw,104px);border-radius:6px}
#profile article p{margin:.2rem 0;font-size:.94rem}
#profile article h3{margin:0;font-size:1.12rem}
#profile article small{color:var(--accent);font-weight:600}
#profile #members{position:relative}
#profile #members>span[aria-hidden]{position:absolute;top:0}
#profile #members article:first-of-type{border:0;padding-top:0}
#profile #members article h3{font-size:1.15rem}
#profile #members article small{display:block;margin:.25rem 0}
#profile #members article p{font-size:1rem;margin:0}
#profile article h4{font-weight:600;font-size:1.12rem}
#profile article>div{min-width:0}
#profile article details{margin-top:.5rem;font-size:.92rem}
#profile article summary{padding:.3rem 0}
#profile article li{margin:.4rem 0 .8rem}
#profile article:target h4{color:var(--accent)}
#profile .group{margin:1.8rem 0 .6rem;color:var(--accent);font-size:1.15rem}

</style>"""
footer = str(doc.footer)



def page(route, title, content):
    folder = Path('src/app') / route
    folder.mkdir(parents=True, exist_ok=True)
    fragment = folder / 'content.html'
    if route:
        content = f'<a href="../">← DynInf Lab</a><h1>{title}</h1>' + content
    fragment.write_text(f'<div id="profile">{content}{footer}</div>{css}')
    (folder / 'page.tsx').write_text(f"""import {{ readFileSync }} from 'node:fs';

export const metadata = {{ title: '{title} | DynInf Lab' }};

export default function Page() {{
  const html = readFileSync('{fragment}', 'utf8');
  return <main dangerouslySetInnerHTML={{{{ __html: html }}}} />;
}}
""")


def preview(key, label, url, body):
    return f"""<section id="{key}"><h2><a href="{url}">{label}</a></h2>
    {body}<a class="more" href="{url}" aria-label="See more: {label}">See more →</a></section>"""


blocks = {}
# News entries are maintained newest first. Archive links point back to home.
news = sections['news'].ul
page('news', 'News', str(news).replace('href="#', 'href="../#'))
recent = ''.join(map(str, news.find_all('li', recursive=False)[:5]))
blocks['news'] = preview('news', 'News', 'news/', f'<ul>{recent}</ul>')

research = sections['research']
for index, heading in enumerate(research.select('h3'), 1):
    heading['id'] = f'topic-{index}'
page('research', 'Research Topics', '<nav><a href="#projects">Research projects ↓</a></nav>' +
     str(research).replace('<h2>Research Topics</h2>', '') + str(sections['projects']))
link = doc.new_tag('a', href='research/')
link.string = research.h2.text
research.h2.clear()
research.h2.append(link)
more = doc.new_tag('a', href='research/')
more['class'] = 'more'
more['aria-label'] = 'See more: Research Topics'
more.string = 'See more →'
research.append(more)
blocks['research'] = str(research)

# The editor maintains most recent issue first, including forthcoming issues.
articles = [item for block in sections['journals'].select('details')
            if block.summary.get_text(strip=True)[:4].isdigit()
            for item in block.select('li')][:5]
publications = '<ol id="journals">' + ''.join(map(str, articles)) + '</ol>'
blocks['publications'] = preview('publications', 'Publications', 'publications/', publications)

for detail in sections['journals'].select('details') + sections['conferences'].select('details'):
    detail['open'] = ''
page('publications', 'Publications',
     '<nav><a href="#journals">Journal articles</a><a href="#conferences">Conference contributions</a></nav>'
     + str(sections['journals']) + str(sections['conferences']))

# Add optional data-photo="../images/name.jpg", data-hobbies, data-motto,
# data-employer and data-research attributes to a member's li in content/members/students.html.
def personal_records(name):
    result = ''
    for section, label in [('journals', 'Journal publications and preprints'),
                           ('conferences', 'Conference records')]:
        entries = []
        for paper in sections[section].select('li'):
            authors = []
            for node in paper.br.next_siblings:
                if node.name == 'br':
                    break
                authors.append(node.get_text() if node.name else str(node))
            names = ''.join(authors).replace('*', '')
            if not re.search(r'(?<![\w-])' + re.escape(name) + r'(?![\w-])', names):
                continue
            title = escape(paper.strong.get_text())
            if paper.a:
                title = f'<a href="{escape(paper.a["href"])}">{title}</a>'
            byline = escape(''.join(authors).strip()).replace(escape(name), f'<strong>{escape(name)}</strong>')
            entries.append(f'<li>{title}<br><span class="authors">{byline}</span><br><em>{escape(paper.em.get_text())}</em></li>')
        if entries:
            result += f'<details><summary>{label} ({len(entries)})</summary><ol>{"".join(entries)}</ol></details>'
    for award in sections['awards'].select('#student-awards li'):
        if name in award.get('data-students', '').split(', '):
            year = award.strong.get_text().split(' · ')[0]
            details = ''.join(str(node) for node in award.br.next_siblings)
            result += f'<p><strong>Award · {year}</strong><br>{details}</p>'
    return result


profiles = {}
groups = {'current': {}, 'former': {}}
# Preserve bookmarks made before the Members section was renamed.
summary = '<span id="supervision" aria-hidden="true"></span>'
for group in sections['members'].select('h3'):
    records = group.find_next_sibling(['ol', 'ul'])
    label = group.text.replace('Postdoctoral Researcher', 'Postdoctoral researchers')
    role = group.text.replace(' students', ' student')
    for item in records.select('li'):
        name = item.strong.text
        period, separator, topic = item.text[len(name):].strip().partition('), ')
        # Only strip the outer pair, preserving parentheses around countries.
        period = period[1:] if period.startswith('(') else period
        if not separator and period.endswith(')'):
            period = period[:-1]
        current = 'Present' in period or 'expected' in period
        status = 'current' if current else 'former'
        slug = escape(name.lower().replace(' ', '-')) + '-' + period[:4]
        topic = item.get('data-research') or topic
        affiliation = item.get('data-affiliation', '').strip()
        line = escape(period) + (' · ' + escape(affiliation) if affiliation else '')
        nationality = item.get('data-nationality', '').strip()
        if nationality:
            line += ' · Nationality: ' + escape(nationality)
        if current:
            summary += (f'<article><div><h3><a href="members/#{slug}">{escape(name)}</a></h3>'
                        f'<small>{escape(role)} · {line}</small>')
            if topic:
                summary += f'<p>{escape(topic)}</p>'
            summary += '</div></article>'

        photo = ''
        if item.get('data-photo'):
            photo = f'<img src="{escape(item["data-photo"])}" alt="{escape(name)}" loading="lazy">'
        card = f'<article id="{slug}">{photo}<div><h4>{escape(name)}</h4><small>{line}</small>'
        if topic:
            card += f'<p>{escape(topic)}</p>'
        if name in profiles:
            anchor, primary = profiles[name]
            card += f'<p><a href="#{anchor}">View full profile ↑</a></p>'
            primary.append(f'{escape(role)} · {line}')
            groups[status].setdefault(label, []).append(card + '</div></article>')
            continue
        history = []
        profiles[name] = (slug, history)
        card += f'<!--history-{slug}-->'
        for key, field in [('interests', 'Research interests'), ('skills', 'Skills'), ('education', 'Education'), ('hobbies', 'Hobbies'), ('motto', 'Motto'), ('employer', 'Employer after graduation')]:
            value = item.get('data-' + key)
            if value:
                card += f'<p><strong>{field}</strong> · {escape(value)}</p>'
        card += personal_records(name)
        groups[status].setdefault(label, []).append(card + '</div></article>')

pi = BeautifulSoup(Path('content/members/pi.html').read_text(), 'html.parser')
members = ('<nav><a href="#current">Current members</a><a href="#former">Former members</a></nav>'
           + '<div id="pi">' + str(pi.article) + str(pi.find(id='education'))
           + str(pi.find(id='work')) + '</div>')
for status, categories in groups.items():
    members += f'<section id="{status}"><h2>{status.title()} members</h2>'
    for label in ('Postdoctoral researchers', 'Doctoral students', 'Master’s students', 'Bachelor’s students'):
        cards = categories.get(label, ['<p>No entries listed.</p>'])
        members += f'<h3 class="group">{escape(label)}</h3>' + ''.join(cards)
    members += '</section>'
for slug, history in profiles.values():
    extra = '<p><strong>Earlier studies</strong> · ' + '<br>'.join(history) + '</p>' if history else ''
    members = members.replace(f'<!--history-{slug}-->', extra)
page('members', 'Members', members)
blocks['awards'] = str(sections['awards'])
blocks['projects'] = str(sections['projects'])
blocks['members'] = preview('members', 'Members', 'members/', summary)
blocks['teaching'] = str(sections['teaching'])
blocks['join'] = Path('content/join.html').read_text()

# Keep the visible sections in the order chosen in the homepage navigation.
links = [a.get('href', '') for a in doc.nav.find_all('a')]
expected = {'#' + key for key in blocks}
if set(links) != expected or len(links) != len(expected):
    raise ValueError(
        'content/profile.html: each homepage link must occur once. '
        f'Missing: {sorted(expected - set(links))}, '
        f'unknown: {sorted(set(links) - expected)}, '
        f'duplicate: {sorted({link for link in links if links.count(link) > 1})}'
    )
home = str(doc.header) + str(doc.nav) + ''.join(blocks[link[1:]] for link in links)
page('', 'Xinhao He', home)
