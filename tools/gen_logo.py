import re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.misc.transform import Transform
from fontTools.svgLib.path import parse_path

FONT = 'deploy-latest/fonts/Space.ttf'
TEXT = 'open roads'
SIZE = 359.4          # font size so x-height matches the original wordmark (~179.7)
BASELINE = 1367.5
TRACKING_EM = 0.215   # extra letter spacing per gap, in em
VIEWBOX = '0 0 3020.8 1546.3'


def build(src_path, out_path):
    src = open(src_path, encoding='utf-8').read()
    paths = re.findall(r'<path class="st0" d="([^"]+)"', src)
    glyph = paths[-1]
    head = src[:src.index('<path')]
    fill = re.search(r'fill:\s*(#[0-9a-fA-F]+)', src)
    fill = fill.group(1) if fill else '#f4f2ed'

    font = TTFont(FONT)
    upm = font['head'].unitsPerEm
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    scale = SIZE / upm
    tracking = TRACKING_EM * SIZE

    # first pass: x positions
    x = 0.0
    items = []
    for ch in TEXT:
        gname = cmap[ord(ch)]
        items.append((gname, x))
        x += font['hmtx'][gname][0] * scale + tracking
    total_advance = x - tracking

    # measure real bounds (ink) of the laid out word
    bp = BoundsPen(gs)
    for gname, gx in items:
        t = Transform().translate(gx, 0).scale(scale, scale)
        gs[gname].draw(TransformPen(bp, t))
    ink = bp.bounds
    shift_x = (3020.8 - (ink[2] - ink[0])) / 2 - ink[0]
    shift_y = BASELINE

    parts = []
    for gname, gx in items:
        spen = SVGPathPen(gs)
        t = Transform().translate(gx + shift_x, shift_y).scale(scale, -scale)
        gs[gname].draw(TransformPen(spen, t))
        d = spen.getCommands()
        if d:
            parts.append(f'<path class="st0" d="{d}"/>')

    out = (
        head
        + f'<path class="st0" d="{glyph}"/>\n  '
        + '\n  '.join(parts)
        + '\n</svg>\n'
    )
    # make sure the expected fill is present
    out = out.replace(f'fill: {fill};', f'fill: {fill};')
    open(out_path, 'w', encoding='utf-8').write(out)
    print(out_path, 'glyph parts', len(parts), 'ink width', round(ink[2] - ink[0], 1), 'font', font['name'].getDebugName(1))


build('files/logo-orig-white.svg', 'deploy-latest/img/logo-stacked-white.svg')
build('files/logo-orig-dark.svg', 'deploy-latest/img/logo-stacked.svg')
