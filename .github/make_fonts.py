"""Add Noto Emoji glyphs to Kivy's Roboto fonts (usage: make_fonts.py emoji.ttf kivy_fonts_dir out_dir)."""
import os
import sys
import tempfile

from fontTools.merge import Merger
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib.instancer import instantiateVariableFont

emoji_path, base_dir, out_dir = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)

for name in ('Roboto-Regular', 'Roboto-Bold', 'RobotoMono-Regular'):
    base_path = os.path.join(base_dir, name + '.ttf')
    base = TTFont(base_path)
    emoji = TTFont(emoji_path)
    if 'fvar' in emoji:
        emoji = instantiateVariableFont(emoji, {'wght': 400})

    # only add characters the base font does not already have
    wanted = set(emoji.getBestCmap()) - set(base.getBestCmap())
    opts = Options()
    opts.layout_features = []
    opts.drop_tables += ['GSUB', 'GPOS', 'GDEF', 'vhea', 'vmtx', 'STAT']
    sub = Subsetter(opts)
    sub.populate(unicodes=wanted)
    sub.subset(emoji)
    upem = base['head'].unitsPerEm
    if emoji['head'].unitsPerEm != upem:
        scale_upem(emoji, upem)

    with tempfile.TemporaryDirectory() as tmp:
        part = os.path.join(tmp, 'emoji.ttf')
        emoji.save(part)
        merged = Merger().merge([base_path, part])
    out = os.path.join(out_dir, name + '-Emoji.ttf')
    merged.save(out)

    cmap = TTFont(out).getBestCmap()
    for ch in (0x41, 0x1F600, 0x1F40D, 0x2764, 0x1F680):
        assert ch in cmap, '%s is missing U+%X' % (name, ch)
    print('made', out, len(cmap), 'characters')
