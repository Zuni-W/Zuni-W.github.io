"""Recover the generated Hexo blog from its original commit.

Idempotent: reads only the original Git snapshot, never the new academic index.
The blog lives under /ctf/ and is shown as “CTF”; only the 404 page stays at the root, where GitHub Pages
looks for it.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
LEGACY = '981c293'
SITE = 'https://zuni-w.github.io'
BLOG = '/ctf/'
MENU = [('/', '学术主页 ↗'), (BLOG, 'CTF'), (f'{BLOG}archives/', '归档'), (f'{BLOG}about/', '关于')]
# The site's tab icon is the maintainer's avatar, on the blog's pages as on the academic ones.
ICONS = ('<link rel="icon" type="image/png" sizes="32x32" href="/assets/avatar-32.png">'
         '<link rel="icon" type="image/png" sizes="64x64" href="/assets/avatar-64.png">')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def nav(active=BLOG):
    """The blog's menu; the page shown is marked active."""
    return '<nav class="menu dis-select">' + ''.join(
        f'<a class="nav-item{" active" if href == active else ""}" href="{href}">{label}</a>' for href, label in MENU) + '</nav>'


def legacy_path(name):
    """Where a file of the original blog lives now."""
    return ROOT / name if name == '404.html' else ROOT / BLOG.strip('/') / name


def adapt(text, home=False, root=False, menu=None):
    """`home` is the blog's first page; `root` is a page that stays at the site root (the 404 page)."""
    here = SITE + ('/' if root else BLOG)
    text = text.replace('王某杂谈', 'CTF')
    # Everything of the old blog sat at the root of the site and moved under /ctf/ with it: links, images,
    # the stylesheet and the scripts, in attributes as well as in the theme's own configuration.
    text = re.sub(r'''(\b[\w:-]+=)(["'])/(?!/)''', lambda m: m[1] + m[2] + BLOG, text)
    text = re.sub(r'''(\b(?:sitesjs|friendsjs)\s*:\s*)(["'])/''', lambda m: m[1] + m[2] + BLOG, text)
    # Absolute addresses of the old blog point at its pages, which moved under /ctf/ with it.
    text = text.replace('http://example.com/index.html', SITE + BLOG if home else here + 'index.html')
    text = text.replace('http://example.com/', here)
    text = re.sub(r'<nav class="menu dis-select">.*?</nav>', lambda m: menu or nav(), text)
    text = text.replace(f'<span class="citation" data-cites="Zuni">[@Zuni]</span>({here})', '<a href="/">Zuni · 王超然</a>')
    # The original generated site has no RSS feed.
    text = re.sub(r'<a [^>]*id="rss".*?</a>', '', text)
    # The sidebar's “欢迎” widget held a placeholder line; the introduction is the 关于 page instead.
    text = re.sub(r"<div class='widget-wrap' id='markdown'>\s*<div class='widget-header[^>]*>\s*<span class='name'>欢迎</span>\s*</div>"
                  r"\s*<div class='widget-body[^>]*>\s*(?:<p>.*?</p>\s*)*</div>\s*</div>\n?", '', text, flags=re.S)
    if root:
        # The 404 page stands for the whole site, so its button leads to the site's own first page.
        text = re.sub(r"(id='back' href=)([\"'])" + re.escape(BLOG) + r'\2', lambda m: m[1] + m[2] + '/' + m[2], text)
    text = text.replace('</head>', '<link rel="stylesheet" href="/assets/blog.css">\n' + ICONS + '\n</head>')
    return text


def restore(name, source):
    """The bytes a file of the original blog has now; `source` is its content in the original commit."""
    if not name.endswith('.html'):
        return source
    root_page = name == '404.html'
    # The archive page marks its own menu item; the 404 page belongs to no section of the blog.
    menu = nav(BLOG + 'archives/') if name == 'archives/index.html' else nav('') if root_page else None
    return adapt(source.decode('utf-8'), home=name == 'index.html', root=root_page, menu=menu).encode('utf-8')


if __name__ == '__main__':
    # -z: Git would otherwise C-quote non-ASCII paths and silently skip the Chinese-named pages.
    files = [name for name in git('ls-tree', '-r', '-z', '--name-only', LEGACY).decode('utf-8').split('\0') if name]
    pages = 0
    for name in files:
        dest = legacy_path(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(restore(name, git('show', f'{LEGACY}:{name}')))
        pages += name.endswith('.html')
    print(f'Preserved {pages} legacy HTML pages under {BLOG}; the 404 page stays at the root.')
