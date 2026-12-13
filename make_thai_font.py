# Merge Thai glyphs from a Thai font into the game's ARCO font -> fonts/ARCO_for_OSX_Thai.ttf
# usage: python make_thai_font.py [thai_font.ttf] [scale]
import sys, os, logging
logging.getLogger('fontTools').setLevel(logging.ERROR)  # harmless "Dropped cmap subtable" notes break PowerShell 5.1 builds
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools import subset
from fontTools.merge import Merger

here = os.path.dirname(os.path.abspath(__file__))
thai_src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'fonts', 'Mitr-Bold.ttf')
# Thai glyph size relative to a plain em-size match; 0.904 makes Mitr's ก about 65% of ARCO's cap height
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.904
base_path = os.path.join(here, 'fonts', 'ARCO_for_OSX_original.ttf')
out_path = os.path.join(here, 'fonts', 'ARCO_for_OSX_Thai.ttf')
tmp_base, tmp_thai = out_path + '.base.tmp', out_path + '.thai.tmp'

def unhint(f):
    for t in ('fpgm', 'prep', 'cvt ', 'gasp', 'hdmx', 'VDMX', 'LTSH', 'kern'):
        if t in f: del f[t]
    for g in f['glyf'].glyphs.values():
        g.expand(f['glyf'])
        if hasattr(g, 'program'): g.program.fromBytecode(b'')
    f['maxp'].maxSizeOfInstructions = 0

base = TTFont(base_path)
upem = base['head'].unitsPerEm
unhint(base)
base.save(tmp_base)

thai = TTFont(thai_src)
opts = subset.Options(); opts.layout_features = ['*']; opts.hinting = False; opts.name_IDs = ['*']; opts.notdef_outline = True
opts.glyph_names = True  # keep names like uni0E49.small so raise_tones can find the variants
sub = subset.Subsetter(opts)
sub.populate(unicodes=list(range(0x0E01, 0x0E5C)) + [0x25CC])  # Thai block + dotted circle for lone marks
sub.subset(thai)
unhint(thai)
scale_upem(thai, round(upem * SCALE))
thai['head'].unitsPerEm = upem  # glyphs stay enlarged by SCALE relative to the base font

TONES = {'uni0E48', 'uni0E49', 'uni0E4A', 'uni0E4B', 'uni0E4C'}  # ่ ้ ๊ ๋ ์ and their .small/.narrow variants
def raise_tones(f):
    """Draw tone marks above the upper-vowel height, moving their GPOS anchors by the same amount.
    With GPOS mark positioning the result is unchanged; without it (unshaped text) marks no longer collide."""
    glyf, cm = f['glyf'], f.getBestCmap()
    names = {g for g in f.getGlyphOrder() if g.split('.')[0] in TONES}
    if not names: return 0
    def bounds(n): g = glyf[n]; g.recalcBounds(glyf); return g.yMin, g.yMax
    lowest = min(bounds(n)[0] for n in names if '.' not in n)
    if lowest > bounds(cm[0x0E31])[1]: return 0  # font already draws tones high (like Sarabun)
    delta = bounds(cm[0x0E31])[1] - lowest + round(upem * 0.03)
    for n in names:
        g = glyf[n]
        if g.isComposite():
            for c in g.components:
                if c.glyphName not in names: c.y += delta
        elif g.numberOfContours > 0:
            g.coordinates.translate((0, delta))
        g.recalcBounds(glyf)
    for lk in f['GPOS'].table.LookupList.Lookup if 'GPOS' in f else []:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if st.LookupType == 4:
                pairs = [(st.MarkCoverage.glyphs, [r.MarkAnchor for r in st.MarkArray.MarkRecord])]
            elif st.LookupType == 6:
                pairs = [(st.Mark1Coverage.glyphs, [r.MarkAnchor for r in st.Mark1Array.MarkRecord])]
                for g, r in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                    pairs.append(([g] * len(r.Mark2Anchor), r.Mark2Anchor))
            else:
                continue
            for glyphs, anchors in pairs:
                for g, a in zip(glyphs, anchors):
                    if g in names and a is not None: a.YCoordinate += delta
    return delta
print('raised tone marks by', raise_tones(thai), 'units')
thai.save(tmp_thai)

merged = Merger().merge([tmp_base, tmp_thai])  # first font wins on shared codepoints, so ARCO Latin is untouched
merged.save(out_path)
os.remove(tmp_base); os.remove(tmp_thai)

# self-check: Thai mapped, ARCO Latin glyphs unchanged, Thai shaping tables present
chk, orig = TTFont(out_path), TTFont(base_path)
cm, ocm = chk.getBestCmap(), orig.getBestCmap()
assert all(c in cm for c in range(0x0E01, 0x0E3B)), 'Thai consonants/vowels missing'
from fontTools.pens.recordingPen import RecordingPen
def outline(f, name):
    p = RecordingPen(); f.getGlyphSet()[name].draw(p); return p.value, f['hmtx'][name][0]
assert all(outline(chk, cm[c]) == outline(orig, ocm[c]) for c in ocm if c >= 0x20), 'ARCO glyphs changed'
assert 'GSUB' in chk and 'GPOS' in chk
print('wrote', out_path, len(chk.getGlyphOrder()), 'glyphs')
