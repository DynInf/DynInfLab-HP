"""Generate the Next.js static routes from the editable lab profile."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup

doc = BeautifulSoup(Path('profile.html').read_text(), 'html.parser')
sections = {s['id']: s for s in doc.select('section')}
css = str(doc.style) + """
<style>
#profile .more{display:inline-block;font-weight:600;margin-top:.6rem}
#profile h2 a,#profile h3 a{color:inherit;text-decoration:none}
#profile h2 a:hover,#profile h3 a:hover{text-decoration:underline}
#profile article{border-top:1px solid var(--rule);padding:1rem 0;display:flex;gap:1rem;align-items:flex-start}
#profile article img{width:clamp(64px,18vw,104px);border-radius:6px}
#profile article p{margin:.2rem 0;font-size:.94rem}
#profile article h3{margin:0;font-size:1.12rem}
#profile article small{color:var(--accent);font-weight:600}
#profile .compact li{margin:.55rem 0}
#profile .compact strong{font-weight:550}
#profile .compact small{display:block}
</style>"""
footer = str(doc.footer)
limit = 5


def page(route, title, content):
    folder = Path('app') / route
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


home = str(doc.header) + str(doc.nav).replace('Supervision</a>', 'Members</a>').replace(
    '</nav>', '<a href="#join">Join Us</a></nav>')
home += str(sections['education']) + str(sections['work'])
topics = ''
for index, heading in enumerate(sections['research'].select('h3'), 1):
    anchor = f'topic-{index}'
    heading['id'] = anchor
    if index <= limit:
        topics += f'<li><a href="research/#{anchor}">{heading.text}</a></li>'
home += preview('research', 'Research Topics', 'research/', f'<ol>{topics}</ol>')
page('research', 'Research Topics', '<nav><a href="#projects">Research projects ↓</a></nav>' +
     str(sections['research']).replace('<h2>Research Topics</h2>', '') + str(sections['projects']))

# Inline figures and captions in the original li stay on the detailed page.
for key, route, label in [
    ('journals', 'publications', 'Journal Publications'),
    ('conferences', 'publications', 'Conference Presentations/Publications'),
    ('projects', 'research', 'Research Projects'),
    ('awards', 'members', 'Awards'),
]:
    entries = []
    for item in sections[key].select('li')[:limit]:
        if key in ('journals', 'conferences'):
            venue = escape(item.em.text) if item.em else ''
            entries.append(f'<li>{item.strong}<small>{venue}</small></li>')
        elif key == 'projects':
            entries.append(f'<li>{item.strong} · {escape(item.br.next_sibling.strip())}</li>')
        else:
            entries.append(str(item))
    home += preview(key, label, f'{route}/#{key}', '<ol class="compact">' + ''.join(entries) + '</ol>')

for detail in sections['journals'].select('details') + sections['conferences'].select('details'):
    detail['open'] = ''
page('publications', 'Publications',
     '<nav><a href="#journals">Journal articles</a><a href="#conferences">Conference contributions</a></nav>'
     + str(sections['journals']) + str(sections['conferences']))

# Add optional data-photo="../media/name.jpg", data-hobbies, data-motto,
# data-employer and data-research attributes to a member's li in profile.html.
people = {}
student_awards = ''
for group in sections['supervision'].select('h3'):
    records = group.find_next_sibling('ol') or group.find_next_sibling('ul')
    if group.text == 'Student awards':
        student_awards = str(group) + str(records)
        continue
    for item in records.select('li'):
        name = item.strong.text
        person = people.setdefault(name, {'history': [], 'fields': {}})
        period, _, topic = item.text[len(name):].strip().partition('), ')
        period = period.lstrip('(').rstrip(')')
        role = group.text.replace(' students', ' student')
        person['history'].append((role, period, topic))
        person['fields'].update(item.attrs)

cards = ''
summary = ''
for index, (name, person) in enumerate(people.items()):
    fields = person['fields']
    slug = escape(name.lower().replace(' ', '-'))
    photo = ''
    if fields.get('data-photo'):
        photo = f'<img src="{escape(fields["data-photo"])}" alt="{escape(name)}" loading="lazy">'
    cards += f'<article id="{slug}">{photo}<div><h3>{escape(name)}</h3>'
    for role, period, topic in person['history']:
        cards += f'<small>{escape(role)} · {escape(period)}</small>'
        if topic:
            cards += f'<p>{escape(topic)}</p>'
        else:
            cards += '<br>'
    for key, label in [('research', 'Research'), ('hobbies', 'Hobbies'), ('motto', 'Motto'), ('employer', 'Employer after graduation')]:
        value = fields.get('data-' + key)
        if value:
            cards += f'<p><strong>{label}</strong> · {escape(value)}</p>'
    cards += '</div></article>'
    role, period, _ = person['history'][0]
    if 'Present' in period:
        summary += f'<li><a href="members/#{slug}">{escape(name)}</a> · {escape(role)}</li>' if summary.count('<li>') < limit else ''

page('members', 'Members', '<nav><a href="#supervision">Students and researchers</a><a href="#awards">Awards</a></nav>'
     '<article><img src="../portrait.png" alt="Xinhao He"><div><h3>Xinhao He</h3><small>Professor · Lab Director</small>'
     '<p>Structural control, sparse monitoring and intelligent diagnostics</p></div></article>'
     '<section id="supervision"><h2>Current and former students and researchers</h2>' + cards + '</section>'
     + str(sections['awards']) + student_awards)
home += preview('supervision', 'Members', 'members/', f'<ul>{summary}</ul>')
page('', 'Xinhao He', home + Path('join.html').read_text())
