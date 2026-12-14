"""Make the tab icons from the avatar: assets/avatar-32.png, avatar-64.png and avatar-180.png.

Run after replacing assets/avatar.jpg. Needs Pillow; the rest of the site needs nothing beyond Python.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
avatar = Image.open(ROOT / 'assets' / 'avatar.jpg').convert('RGB')
for size in (32, 64, 180):  # a tab at single and at double resolution, then the icon iOS uses
    dest = ROOT / 'assets' / f'avatar-{size}.png'
    avatar.resize((size, size), Image.LANCZOS).save(dest, optimize=True)
    print(f'Written {dest.relative_to(ROOT)}')
