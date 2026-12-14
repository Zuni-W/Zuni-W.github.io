"""Build the two academic homepages and merge the CTF pages into the restored blog.

Standard-library Python only; no network or deployment. The original blog is read from its commit in this
repository through git, as migrate_blog.py does.
"""
import json
import re
from html import escape as esc
from pathlib import Path
from migrate_blog import BLOG as BLOG_HOME, ICONS, LEGACY, git, legacy_path, nav, restore

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
CTF = json.loads((ROOT / 'ctf.json').read_text(encoding='utf-8'))


def ranked(item, lang, cls):
    """The label naming how a venue is rated, where the data gives one."""
    return f'<span class="{cls}">{esc(item["rank"][lang])}</span>' if lang in item.get('rank', {}) else ''


def build(lang):
    zh = lang == 'zh'
    def t(cn, en):
        return cn if zh else en
    def heading(number, title, english):
        return f'<div class="section-heading"><span class="section-number">{number}</span><h2>{title}</h2><span class="section-label">{english}</span></div>'
    news = []
    for item in DATA['news']:
        text = esc(item[lang])
        if item.get('url'):
            text = f'<a href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">{text}<span class="external" aria-hidden="true"> ↗</span></a>'
        news.append(f'<li><time datetime="{esc(item["date"])}">{esc(item["date"])}</time><p>{text}</p></li>')
    services = ''.join(
        f'<li><span class="service-venue">{esc(item["venue"])}</span><span class="service-role">{esc(item[lang])}</span>{ranked(item, lang, "service-note")}</li>'
        for item in DATA['service'])
    papers = []
    for i, p in enumerate(DATA['publications']):
        authors = esc(p.get('authors', '')).replace('C. Wang', '<strong>C. Wang</strong>')
        note = f'<p class="paper-note">{esc(p[lang])}</p>' if lang in p else ''
        first = '<span class="first-author">' + t('第一作者', 'First author') + '</span>' if p.get('first') else ''
        papers.append(f'''<article class="paper"><span class="paper-index">{i+1:02d}</span><div>
          <div class="paper-meta"><span>{esc(p['venue'])}</span>{ranked(p, lang, 'venue-rank')}{first}</div>
          <h3><a href="{esc(p['url'])}" target="_blank" rel="noopener noreferrer">{esc(p['title'])}<span class="external" aria-hidden="true"> ↗</span></a></h3>
          {f'<p class="authors">{authors}</p>' if authors else ''}{note}
          <a class="paper-link" href="{esc(p['url'])}" target="_blank" rel="noopener noreferrer">{t('论文', 'Paper')} ↗</a>
        </div></article>''')
    interests = [
        ('01', '格密码与侧信道分析', 'Lattice cryptanalysis', '结合精确、近似与混合 hint，研究侧信道信息辅助的秘密恢复与格求解方法。', 'Secret recovery from perfect, approximate and mixed hints, combining side-channel information with lattice methods.', 'LWE · Hints · Secret recovery'),
        ('02', '可组合硬件掩码', 'Composable masking', '研究高阶掩码构件的安全性与实现效率，降低硬件面积和随机数开销。', 'Secure and efficient higher-order masking gadgets with lower hardware area and randomness costs.', 'Hardware · Masking · Verification'),
        ('03', '后量子密码实现安全', 'Post-quantum security', '围绕后量子密码的软硬件实现，开展侧信道分析、故障攻击与防护研究。', 'Side-channel analysis, fault attacks and countermeasures for software and hardware implementations of post-quantum cryptography.', 'PQC · Fault attacks · MILP')
    ]
    research = ''.join(f'<article class="research-card"><span class="research-number">{n}</span><h3>{t(cn,en)}</h3><p>{t(cd,ed)}</p><small>{tags}</small></article>' for n,cn,en,cd,ed,tags in interests)
    description = t('王超然（Zuni），山东大学网络空间安全学院博士研究生。研究格密码侧信道分析、可组合硬件掩码与后量子密码实现安全。', 'Chaoran Wang (Zuni), PhD student at Shandong University. Research in lattice cryptanalysis, composable hardware masking and post-quantum implementation security.')
    canonical = 'https://zuni-w.github.io/' + ('' if zh else 'en/')
    html = f'''<!doctype html>
<html lang="{t('zh-CN','en')}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{t('王超然 · Chaoran Wang','Chaoran Wang · 王超然')} | {t('学术主页','Academic homepage')}</title>
  <meta name="description" content="{esc(description)}"><meta name="theme-color" content="#faf9f6">
  <link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="zh-CN" href="https://zuni-w.github.io/">
  <link rel="alternate" hreflang="en" href="https://zuni-w.github.io/en/"><link rel="alternate" hreflang="x-default" href="https://zuni-w.github.io/">
  <meta property="og:type" content="profile"><meta property="og:title" content="Chaoran Wang · 王超然">
  <meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{canonical}">
  <meta property="og:image" content="https://zuni-w.github.io/assets/avatar.jpg">
  {ICONS}<link rel="apple-touch-icon" href="/assets/avatar-180.png"><link rel="stylesheet" href="/assets/academic.css">
  <script src="/assets/academic.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">{t('跳转到正文','Skip to content')}</a>
<header class="site-header"><div class="header-inner">
  <a class="wordmark" href="{t('/','/en/')}">ZUNI<span class="wordmark-dot">.</span><span class="wordmark-sub">{t('学术主页','RESEARCH')}</span></a>
  <div class="header-actions"><a class="language" href="{t('/en/','/')}" lang="{t('en','zh-CN')}" aria-label="{t('Switch to English','切换到中文')}">{t('EN','中文')}</a>
  <nav class="site-switch" aria-label="{t('切换站点','Switch sites')}"><a class="selected" aria-current="page" href="{t('/','/en/')}">{t('学术','Academic')}</a><a href="/ctf/">CTF <span aria-hidden="true">↗</span></a></nav></div>
</div></header>
<div class="layout">
<aside class="profile" aria-label="{t('个人信息','Profile')}">
  <div class="portrait-wrap"><img class="portrait" src="/assets/avatar.jpg" alt="{t('Zuni 的青绿色几何头像','Zuni’s teal geometric avatar')}" width="480" height="480"><span class="photo-caption">QINGDAO, CHINA</span></div>
  <p class="profile-kicker">CHAORAN WANG · ZUNI</p><h1>{t('王超然','Chaoran Wang')}</h1><p class="other-name">{t('Chaoran Wang','王超然')} <span>/ Zuni</span></p>
  <p class="position">{t('博士研究生 · 网络空间安全','PhD Student · Cyberspace Security')}</p>
  <p class="affiliation">{t('山东大学 · 网络空间安全学院','School of Cyber Science and Technology<br>Shandong University')}</p>
  <div class="profile-links"><a href="mailto:{DATA['email']}"><span aria-hidden="true">↗</span> {DATA['email']}</a><a href="https://orcid.org/{DATA['orcid']}" target="_blank" rel="noopener noreferrer"><span aria-hidden="true">↗</span> ORCID</a><a href="https://github.com/Zuni-W" target="_blank" rel="noopener noreferrer"><span aria-hidden="true">↗</span> GitHub</a></div>
  <nav class="section-nav" aria-label="{t('本页目录','On this page')}"><a href="#about">{t('关于我','About')}</a><a href="#news">News</a><a href="#research">{t('研究方向','Research')}</a><a href="#publications">{t('学术论文','Publications')}</a><a href="#service">{t('学术服务','Academic service')}</a><a href="#experience">{t('经历与荣誉','Experience & honors')}</a></nav>
  <a class="blog-note" href="/ctf/"><span>{t('另一面 / 旧博客','The other side / old blog')}</span><strong>CTF ↗</strong></a>
</aside>
<main id="main">
<section id="about" class="intro">
  <p class="eyebrow"><span class="little-square"></span> CRYPTOGRAPHY & IMPLEMENTATION SECURITY</p>
  <h2 class="hero-title">{t('理解泄漏，<br><em>构建安全。</em>','Understanding leakage.<br><em>Building security.</em>')}</h2>
  <p class="intro-lead">{t('你好，我是王超然，也叫 Zuni。','Hello, I’m Chaoran. You can also call me Zuni.')}</p>
  <p>{t('我在山东大学网络空间安全学院攻读博士学位，导师为王美琴教授。我的研究聚焦密码实现安全，从可组合硬件掩码出发，逐步延伸到格密码的侧信道分析与秘密恢复。','I am a PhD student at the School of Cyber Science and Technology, Shandong University, advised by Prof. Meiqin Wang. My research focuses on cryptographic implementation security, from composable hardware masking to side-channel analysis and secret recovery in lattice-based cryptography.')}</p>
  <p>{t('目前，我关注如何将侧信道提供的 hint 与不同方法依照场景进行结合，用于理解和评估后量子密码实现的安全性。','I currently study how side-channel hints can be combined with different methods as each scenario calls for, to understand and evaluate the security of post-quantum implementations.')}</p>
  <div class="intro-links"><a class="primary-link" href="#publications">{t('查看学术论文','Explore publications')} <span aria-hidden="true">↓</span></a><a href="mailto:{DATA['email']}">{t('邮件联系','Get in touch')} ↗</a></div>
  <div class="research-line"><span>{t('研究关键词','RESEARCH FOCUS')}</span><p>Lattice cryptanalysis <i>·</i> Hardware masking <i>·</i> Post-quantum cryptography</p></div>
</section>
<section id="news">
  {heading('01','News',t('近期动态',''))}
  <ul class="news-list">{''.join(news)}</ul>
</section>
<section id="research">
  {heading('02',t('研究方向','Research interests'),'RESEARCH' if zh else '')}
  <div class="research-grid">{research}</div>
</section>
<section id="publications">
  {heading('03',t('学术论文','Publications'),'PUBLICATIONS' if zh else '')}
  <p class="section-intro">{t('研究工作发表于硬件安全顶会 TCHES（清华 A 类会议）、安全四大顶会之一 USENIX Security（CCF A 类）等会议与期刊。','My work appears at TCHES, the top conference on hardware security (TH-CPL A-class), at USENIX Security, one of the four top security conferences (CCF-A class), and elsewhere.')}</p>
  <div class="publication-list">{''.join(papers)}</div>
</section>
<section id="service">
  {heading('04',t('学术服务','Academic service'),'SERVICE' if zh else '')}
  <ul class="service-list">{services}</ul>
</section>
<section id="experience">
  {heading('05',t('经历与荣誉','Experience & honors'),'BACKGROUND' if zh else '')}
  <h3 class="subheading">{t('教育与经历','Education & experience')}</h3>
  <div class="timeline">
    <article><time>{t('2024 — 至今','2024 — Present')}</time><div><h4>{t('山东大学 · 网络空间安全','Shandong University · Cyberspace Security')}</h4><p>{t('硕博连读，2026 年进入博士阶段 · 导师：王美琴教授','Integrated Master’s–PhD; doctoral stage since 2026 · Advisor: Prof. Meiqin Wang')}</p></div></article>
    <article><time>2020 — 2024</time><div><h4>{t('山东大学 · 信息安全','Shandong University · Information Security')}</h4><p>{t('本科','Bachelor’s degree')}</p></div></article>
    <article><time>{t('2025 年10月加入','Since October 2025')}</time><div><h4>{t('华为难题揭榜“火花奖”项目（鞠雷教授主持）','Huawei Spark Award challenge project (led by Prof. Lei Ju)')}</h4><p>{t('参与第 110 期华为难题攻关，负责标准密码算法的 NPU 实现：提供首个高性能密码学原型；面向交付指标，探索了将部分加解密计算映射到不同特殊运算单元的实现方式。','Worked on Huawei challenge No. 110, implementing standard cryptographic algorithms on the NPU: delivered the first high-performance cryptographic prototype and, towards the delivery targets, explored mapping parts of the cipher onto different special-purpose computing units.')}</p></div></article>
    <article><time>2022 — 2023</time><div><h4>{t('华为技术有限公司','Huawei Technologies')}</h4><p>{t('硬件安全实习 · 密码引擎、Titan-M 逆向与 BIOS 模拟','Hardware security intern · Cryptographic engines, Titan-M reverse engineering and BIOS simulation')}</p></div></article>
  </div>
  <h3 class="subheading">{t('荣誉与组织经历','Honors & leadership')}</h3>
  <ul class="honors"><li><time>2025</time><span>{t('山东大学研究生校长奖 · 国家奖学金','Shandong University President’s Award for Master’s Students · National Scholarship')}</span></li><li><time>2025</time><span>{t('中央网信办“学生资助计划”课题资助','Research grant, Cyberspace Administration of China student funding programme')}</span></li><li><time>2024</time><span>{t('HASHTEAM 总负责人 · CTFtime 中国第 10、全球第 167','Team leader, HASHTEAM · CTFtime: 10th in China, 167th worldwide')}</span></li><li><time>2021</time><span>{t('L3HCTF 冠军（XCTF 国际联赛）· Nepnep 密码组负责人','L3HCTF champion (XCTF International League) · Crypto team leader, Nepnep')}</span></li></ul>
</section>
<section class="contact-panel" aria-label="{t('联系','Contact')}"><div><p class="eyebrow">LET’S CONNECT</p><h2>{t('欢迎交流与合作。','Let’s talk cryptography.')}</h2><p>{t('关于密码实现安全、格密码分析，或一个有趣的想法。','Implementation security, lattice cryptanalysis, or an interesting idea.')}</p></div><a href="mailto:{DATA['email']}" aria-label="{t('发送邮件','Send an email')}" class="contact-arrow">↗</a></section>
<footer><span>© 2026 Chaoran Wang · Zuni</span><span>{t('更新于','Updated')} {DATA['updated']}</span><a href="#top" class="back-top">{t('回到顶部','Back to top')} ↑</a></footer>
</main></div>
</body></html>'''
    # The document itself is the top target, including for keyboard navigation.
    html = html.replace('<body>', '<body id="top">')
    dest = ROOT / ('index.html' if zh else 'en/index.html')
    dest.parent.mkdir(parents=True, exist_ok=True)
    html = '\n'.join(line.rstrip() for line in html.splitlines()) + '\n'
    dest.write_text(html, encoding='utf-8', newline='')
    print(f'Built {dest.relative_to(ROOT)}')


SITE = 'https://zuni-w.github.io'
# The blog lives under /ctf/ and is shown as “CTF”; the academic homepage has the root of the site.
# BLOG_HOME and nav() come from migrate_blog.py, the script that restores the blog's pages under /ctf/.
BLOG_DIR = ROOT / BLOG_HOME.strip('/')
RECORD = f'{BLOG_HOME}record/'  # the CTF archive and its write-ups, posts of the blog like any other
# The old blog's page shell (Stellar), with {{TOKENS}} where a page fills in its own content.
CHROME = (BLOG_DIR / 'blog-chrome.html').read_text(encoding='utf-8')


def outside(url, text):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{text} ↗</a>'


def heading_ids_and_toc(article):
    """Give h2/h3 an id and build the theme's table of contents from them."""
    used, entries = set(), []

    def add(m):
        tag, inner = m.group(1), m.group(2)
        text = re.sub(r'<[^>]+>', '', inner).strip()
        hid = re.sub(r'[^\w\u4e00-\u9fff-]+', '-', text.lower()).strip('-') or 'section'
        base, n = hid, 2
        while hid in used:
            hid, n = f'{base}-{n}', n + 1
        used.add(hid)
        entries.append((tag, hid, text))
        return f'<{tag} id="{esc(hid)}">{inner}</{tag}>'

    article = re.sub(r'<(h2|h3)>(.*?)</\1>', add, article, flags=re.S)
    if not entries:
        return article, ''
    out, stack = [], []

    def close():
        while stack:
            out.append('</ol></li>' if stack.pop() == 'child' else '</li>')

    for tag, hid, text in entries:
        if tag == 'h2':
            close()
            out.append(f'<li class="toc-item toc-level-2"><a class="toc-link" href="#{esc(hid)}"><span class="toc-text">{esc(text)}</span></a>')
            stack.append('item')
        elif stack:
            if stack[-1] == 'item':
                out.append('<ol class="toc-child">')
                stack[-1] = 'child'
            out.append(f'<li class="toc-item toc-level-3"><a class="toc-link" href="#{esc(hid)}"><span class="toc-text">{esc(text)}</span></a></li>')
    close()
    toc = ('<div class="widget-wrap" id="toc"><div class="widget-header h4 dis-select"><span class="name">本文目录</span></div>'
           '<div class="widget-body fs14 post"><div class="doc-tree active"><ol class="toc">' + ''.join(out) + '</ol></div></div></div>')
    return article, toc


def blog_page(title, description, path, date, crumbs, article, verb, menu, read_next=''):
    """One page of the blog written by this script: its shell and footer come from ctf/blog-chrome.html."""
    meta = '\n'.join([
        f'<meta name="description" content="{esc(description)}">',
        '<meta property="og:type" content="article">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:url" content="{SITE}{esc(path)}">',
        '<meta property="og:site_name" content="CTF">',
        f'<meta property="og:description" content="{esc(description)}">',
        '<meta property="og:locale" content="zh_CN">',
        f'<meta property="article:published_time" content="{date}T00:00:00.000Z">',
        f'<meta property="article:modified_time" content="{date}T00:00:00.000Z">',
        '<meta property="article:author" content="Zuni">',
        '<meta property="article:tag" content="CTF">',
    ])
    parts = ''.join(
        f"    <span class=\"sep\"></span>\n    <a class='cap breadcrumb' href='{href}'>{esc(label)}</a>\n" if href
        else f"    <span class=\"sep\"></span>\n    {esc(label)}\n"
        for label, href in crumbs)
    bread = (f"<div id='breadcrumb'>\n    <a class='cap breadcrumb' href='{BLOG_HOME}'>主页</a>\n" + parts + "  </div>\n"
             f"  <div id='post-meta'>\n    {verb}&nbsp;<time datetime='{date}T00:00:00.000Z'>{date}</time>\n  </div>")
    article, toc = heading_ids_and_toc(article)
    fill = {'{{TITLE}}': esc(title), '{{META}}': meta, '{{NAV}}': menu, '{{TOC}}': toc, '{{BREAD}}': bread, '{{ARTICLE}}': article, '{{NEXT}}': read_next}
    html = CHROME
    for token, value in fill.items():
        html = html.replace(token, value)
    return html


def writeup_href(w):
    return f'{RECORD}{w["page"]}/' if w.get('page') else w['url']


def link_attr(w):
    return '' if w.get('page') or not w['url'].startswith('http') else ' target="_blank" rel="noopener noreferrer"'


def by_date(writeups):
    return sorted(writeups, key=lambda w: w['date'], reverse=True)


def build_ctf():
    """The CTF record, a post of the blog. ctf.json holds only contests the maintainer personally played in."""
    def row(r):
        team = f'<p class="ctf-team">{esc(r["team"])}</p>' if r.get('team') else ''
        detail = f'<p class="ctf-detail">{esc(r["detail"])}</p>' if r.get('detail') else ''
        links = f'<a href="{RECORD}{esc(r["writeup"])}/">题解 ↗</a>' if r.get('writeup') else ''
        links += outside(r['url'], esc(r['source'])) if r.get('url') else ''
        return (f'<div class="ctf-row"><time>{esc(r["when"])}</time><div>{team}<h3>{esc(r["event"])}</h3>{detail}</div>'
                f'<div class="ctf-result"><strong>{esc(r["result"])}</strong>{links}</div></div>')
    records = ''.join(row(r) for r in CTF['results'])
    writeups = ''.join(
        f'<li><time>{esc(w["date"])}</time><span>{esc(w["contest"])} · <a href="{esc(writeup_href(w))}"{link_attr(w)}>{esc(w["title"])} ↗</a></span></li>'
        for w in by_date(CTF['writeups']))
    teams = ''.join(
        f'<article class="ctf-team-card"><h3>{esc(t["name"])}</h3><p>{esc(t["role"])}</p><p class="ctf-links">{" · ".join(outside(l["url"], esc(l["label"])) for l in t["links"])}</p></article>'
        for t in CTF['teams'])
    intro = ''.join(f'<p>{esc(p)}</p>' for p in CTF['intro'])
    article = f'''<article class='content md post ctf'>
<h1 class="article-title"><span>CTF 档案</span></h1>
<p class="ctf-lead">{esc(CTF['lead'])}</p>
{intro}
<h2>比赛记录</h2>
<div class="ctf-records">{records}</div>
<p class="ctf-note">只列本人实际参加并留下记录的比赛：每一行都有本人在战队看板上署名的题目、本人写的题解，或简历与荣誉材料为据。{esc(CTF['record_note'])}两支战队的完整战绩包含其他队员，见下方战队一节。</p>
<h2>题解</h2>
<ul class="ctf-writeups">{writeups}</ul>
<h2>战队</h2>
<div class="ctf-teams">{teams}</div>
</article>'''
    html = blog_page('CTF 档案', '王超然的 CTF 参赛记录：随 HASHTEAM 与 Nepnep 参加的比赛、成绩与当年的题解。', RECORD, CTF['updated'],
                     [('CTF 档案', '')], article, verb='更新于', menu=nav(BLOG_HOME))
    dest = BLOG_DIR / 'record' / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding='utf-8', newline='')
    print(f'Built {dest.relative_to(ROOT)}')


def build_writeup(w):
    """A write-up mirrored from its original publication; its body lives in ctf/writeups/<page>.html.

    `source.url` is absent when the original is a private team document: then only the label is shown.
    """
    body = (BLOG_DIR / 'writeups' / f'{w["page"]}.html').read_text(encoding='utf-8').strip()
    source, blurb, note = w['source'], w.get('blurb', ''), w.get('note', '')
    if source.get('url'):
        origin = f'首发于 <a href="{esc(source["url"])}" target="_blank" rel="noopener noreferrer">{esc(source["label"])} ↗</a>'
    else:
        origin = f'整理自 {esc(source["label"])}'
    article = f'''<article class='content md post ctf'>
<h1 class="article-title"><span>{esc(w['title'])}</span></h1>
<p class="ctf-meta">{esc(w['contest'])} · <time datetime="{esc(w['date'])}">{esc(w['date'])}</time> · {origin} · <a href="{RECORD}">返回 CTF 档案</a></p>
{f'<p class="ctf-blurb">{esc(blurb)}</p>' if blurb else ''}
<div class="ctf-body">
{body}
</div>
{f'<p class="ctf-note">{esc(note)}</p>' if note else ''}
</article>'''
    read_next = (f'<div class="related-wrap" id="read-next"><section class="header cap theme"><span>接下来阅读</span></section>'
                 f'<section class="body"><div class="post-title h2"><a href="{RECORD}">CTF 档案</a></div></section></div>')
    html = blog_page(w['title'], f'{w["contest"]}的题解。', f'{RECORD}{w["page"]}/', CTF['updated'],
                     [('CTF 档案', RECORD), ('题解', '')], article, verb='发布于', menu=nav(BLOG_HOME), read_next=read_next)
    dest = BLOG_DIR / 'record' / w['page'] / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding='utf-8', newline='')
    print(f'Built {dest.relative_to(ROOT)}')


def build_about():
    """The blog's “关于” page carries the introduction the maintainer wrote for the CTF archive."""
    paragraphs = ''.join(f'<p>{esc(p)}</p>' for p in CTF['intro'])
    article = f'''<article class='content md post'>
<h1 class="article-title"><span>关于我</span></h1>
{paragraphs}
<p>比赛记录与题解见 <a href="{RECORD}">CTF 档案</a>。</p>
</article>'''
    html = blog_page('关于我', '王超然的自述。', f'{BLOG_HOME}about/', CTF['updated'], [('关于我', '')], article,
                     verb='更新于', menu=nav(f'{BLOG_HOME}about/'))
    dest = BLOG_DIR / 'about' / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding='utf-8', newline='')
    print(f'Built {dest.relative_to(ROOT)}')


def eol_of(text):
    """The line ending a restored page uses most; lines inserted into it follow suit."""
    crlf = text.count('\r\n')
    return max((crlf, '\r\n'), (text.count('\r') - crlf, '\r'), (text.count('\n') - crlf, '\n'))[1]


def place(text, marker, block, anchor_pattern):
    """Keep `block` between two marker comments in a restored blog page; insert it at the anchor on first use.

    The page is read and written without newline translation: the Hexo output mixes CRLF, lone
    CR and LF, and rewriting those endings would turn whole pages into diffs.
    """
    open_m, close_m = f'<!-- {marker} -->', f'<!-- /{marker} -->'
    eol = eol_of(text)
    block = block.replace('\r\n', '\n').replace('\n', eol)
    wrapped = f'{open_m}{eol}{block}{eol}{close_m}'
    if open_m in text:
        return re.sub(re.escape(open_m) + r'[\s\S]*?' + re.escape(close_m), lambda m: wrapped, text)
    html, n = re.subn(anchor_pattern, lambda m: m.group(1) + eol + wrapped, text, count=1)
    if not n:
        raise SystemExit(f'{marker}: anchor not found')
    return html


# The CTF archive is part of the blog: its pages are posts in the post list, the archive and the
# “最近更新” widget, mixed with the posts of the original blog by date.
PER_PAGE = 10  # posts per page in the original blog
RECENT_POSTS = 6  # entries in the theme's “最近更新” widget
CARD = re.compile(r'<a class="post-card post article"[\s\S]*?</article></a>')
POST_LIST = re.compile(r'(<div class="post-list post">)([\s\S]*?)(</div>\s*<div class=\'paginator-wrap)')
# Only what stands inside the widget body is matched — entries, marker comments, whitespace — so that the
# tags closing the widget are never touched.
RECENT_WIDGET = re.compile(
    r'(<div class="widget-header h4 dis-select"><span class=.name.>最近更新</span></div><div class="widget-body fs14">)'
    r'(?:\s|<!--[\s\S]*?-->|<div class="post-title reveal"><div class="cap"><time>[^<]*</time></div><a href="[^"]*">[^<]*</a></div>)*')


def writeup_excerpt(w):
    """The line under a write-up's title in the post list: which contest it belongs to."""
    contest = w['contest']
    kind = '出题人题解' if '出题人题解' in contest else '题解'
    name = contest.split(' · ')[0]
    return f"{name}{' ' if re.search(r'[A-Za-z0-9]$', name) else ''}的{kind}。"


def post_card(href, title, excerpt, date):
    return (f'<a class="post-card post article" href="{esc(href)}"><article class="excerpt md">\n\n<h2 class="post-title">\n  {esc(title)}\n</h2>\n'
            f"<div class='excerpt'>\n  <p>{esc(excerpt)}</p>\n</div>\n"
            f"<div class='meta cap'>\n  <span class='cap' id='post-meta'>\n    发布于&nbsp;<time datetime='{esc(date)}'>{esc(date)}</time>\n  </span>\n</div>\n</article></a>")


def original_list_pages():
    """The pages of the post list as the original blog had them, by their names in the original commit."""
    names = git('ls-tree', '-r', '-z', '--name-only', LEGACY).decode('utf-8').split('\0')
    return [name for name in names if name == 'index.html' or re.fullmatch(r'page/\d+/index\.html', name)]


def blog_pages():
    """Restored pages of the blog: posts, lists, tags and the 404 page; not the academic pages, nor what
    build.py generates itself (the CTF record, the 关于 page, the page shell and the write-up bodies)."""
    yield ROOT / '404.html'
    for path in sorted(BLOG_DIR.rglob('*.html')):
        if path.relative_to(BLOG_DIR).parts[0] in ('record', 'about', 'writeups', 'blog-chrome.html'):
            continue
        yield path


def blog_posts():
    """Every post of the merged blog, newest first.

    Each is (href, sortable date, title shown on the card, label in lists, card HTML). The cards of the
    original posts are read from the original blog's own list pages, in the original commit, and written
    back untouched: so the list never depends on what an earlier run left on disk.
    """
    posts = [(RECORD, CTF['updated'], 'CTF 档案', 'CTF 档案', post_card(RECORD, 'CTF 档案', CTF['lead'], CTF['updated']))]
    for w in by_date(CTF['writeups']):
        if w.get('page'):
            date = w['date'] + '-00' * (2 - w['date'].count('-'))  # a month sorts before the days it holds
            href = f'{RECORD}{w["page"]}/'
            posts.append((href, date, w['title'], f'{w["contest"]} · {w["title"]}', post_card(href, w['title'], writeup_excerpt(w), w['date'])))
    old = []
    for name in original_list_pages():
        text = restore(name, git('show', f'{LEGACY}:{name}')).decode('utf-8')
        region = POST_LIST.search(text)
        if not region:
            raise SystemExit(f'{name}: post list not found in the original commit')
        cards = CARD.findall(region.group(2))
        if len(cards) != text.count('post-card post article'):
            raise SystemExit(f'{name}: a post card lies outside the list in the original commit')
        for card in cards:
            href = re.match(r'<a class="post-card post article" href="([^"]+)">', card).group(1)
            when = re.search(r"<time datetime='([^']+)'", card).group(1)
            title = re.search(r'<h2 class=.post-title.>\s*([\s\S]*?)\s*</h2>', card).group(1)
            old.append((href, when[:10], title, title, card))
    return sorted(posts + old, key=lambda p: p[1], reverse=True)


def paginate(text, number, total):
    """Point a page of the post list at its neighbours; page 1 is the blog home."""
    prev = BLOG_HOME if number <= 2 else f'{BLOG_HOME}page/{number - 1}/'
    nxt = BLOG_HOME if number == total else f'{BLOG_HOME}page/{number + 1}/'
    text = re.sub(r"<a class='paginator prev(?: disable)?' href='[^']*'>+", lambda m: f"<a class='paginator prev{' disable' if number == 1 else ''}' href='{prev}'>", text, count=1)
    text = re.sub(r"<a class='paginator next(?: disable)?' href='[^']*'>+", lambda m: f"<a class='paginator next{' disable' if number == total else ''}' href='{nxt}'>", text, count=1)
    return re.sub(r"(<div class='paginator current'>\s*)\d+(<span class='sep'></span>)\d+", lambda m: f'{m[1]}{number}{m[2]}{total}', text, count=1)


def merge_post_list(posts):
    """Fill the pages of the post list, ten posts to a page.

    The original blog has five of them. When the merged blog needs a sixth, it is made as a copy of the
    fifth; the copy is made anew on every run, so that it follows the page it was copied from and goes
    when it is no longer needed.
    """
    pages = [legacy_path(name) for name in original_list_pages()]
    texts = [path.read_text(encoding='utf-8', newline='') for path in pages]
    for path in (BLOG_DIR / 'page').glob('*/index.html'):
        if path not in pages:
            path.unlink()
            if not any(path.parent.iterdir()):
                path.parent.rmdir()
    total = -(-len(posts) // PER_PAGE)
    while len(pages) < total:
        # A new page starts as a copy of the last original one; the list and the pager below make it its own page.
        number = len(pages) + 1
        clone, found = re.subn(r'(<meta property="og:url" content=")[^"]*(")', lambda m: f'{m[1]}{SITE}{BLOG_HOME}page/{number}/index.html{m[2]}', texts[-1], count=1)
        if not found:
            raise SystemExit('og:url not found: cannot derive a new page of the post list')
        pages.append(BLOG_DIR / 'page' / str(number) / 'index.html')
        texts.append(clone)
    for number, (path, text) in enumerate(zip(pages, texts), 1):
        eol = '\r\n' if eol_of(text) == '\r\n' else '\n'
        listing = f'<!-- ctf:list -->{eol}{eol.join(p[4] for p in posts[(number - 1) * PER_PAGE:number * PER_PAGE])}{eol}<!-- /ctf:list -->{eol}'
        html = POST_LIST.sub(lambda m: m.group(1) + eol + listing + m.group(3), text, count=1)
        html = paginate(html, number, total)
        if html != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding='utf-8', newline='')
            print(f'Merged into {path.relative_to(ROOT)}')


def merge_archive(posts):
    """The archive lists the CTF pages under their years, in the same shape as the original year cards."""
    years = {}
    for href, date, _, label, _ in posts:
        if href.startswith(RECORD):
            years.setdefault(date[:4], []).append((href, date[5:].replace('-00', ''), label))
    blocks = []
    for year in sorted(years, reverse=True):
        rows = ''.join(f'<div><a class=\'post fs14\' href="{esc(href)}"><time>{esc(when)}</time><span>{esc(label)}</span></a></div>' for href, when, label in years[year])
        blocks.append(f"<article class='post-card' id='archive'>\n  <div class='list-title h4'>{year}</div>\n{rows}</article>")
    archive = BLOG_DIR / 'archives' / 'index.html'
    archive.write_text(place(archive.read_text(encoding='utf-8', newline=''), 'ctf:archive', ''.join(blocks), r"(<div class='post-list'>)"), encoding='utf-8', newline='')


def merge_recent(posts):
    """The “最近更新” widget of every blog page lists the newest posts of the whole blog."""
    recent = ''.join(
        f'<div class="post-title reveal"><div class="cap"><time>{esc(date.replace("-00", ""))}</time></div><a href="{esc(href)}">{esc(label)}</a></div>'
        for href, date, _, label, _ in posts[:RECENT_POSTS])
    for path in blog_pages():
        text = path.read_text(encoding='utf-8', newline='')
        if not RECENT_WIDGET.search(text):
            continue
        eol = '\r\n' if eol_of(text) == '\r\n' else '\n'
        html = RECENT_WIDGET.sub(lambda m: m.group(1) + eol + f'<!-- ctf:recent -->{eol}{recent}{eol}<!-- /ctf:recent -->' + eol, text, count=1)
        if html == text:
            continue
        # The match must end right where the widget body closes; anything else means the page changed shape.
        if not re.match(r'</div>\s*</div>', html[RECENT_WIDGET.search(html).end():]):
            raise SystemExit(f'{path.relative_to(ROOT)}: “最近更新” widget has an unexpected shape')
        path.write_text(html, encoding='utf-8', newline='')


if __name__ == '__main__':
    build('zh')
    build('en')
    build_ctf()
    build_about()
    for item in CTF['writeups']:
        if item.get('page'):
            build_writeup(item)
    posts = blog_posts()
    merge_post_list(posts)
    merge_archive(posts)
    merge_recent(posts)
