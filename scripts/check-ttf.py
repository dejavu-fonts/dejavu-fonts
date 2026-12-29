#!/usr/bin/env fontforge
# Checks the built TTF files for mistakes that don't break the build.
# usage:
#   fontforge -lang=py -script check-ttf.py VERSION *.ttf
import fontforge, os, re, sys, unicodedata

def read_kerning(font):
    """Returns a function that gives the kerning between two glyphs."""
    lookups = []
    for lookup in font.gpos_lookups:
        kind, flags, features = font.getLookupInfo(lookup)
        if kind == "gpos_pair" and "kern" in [feature[0] for feature in features]:
            lookups.append([])
            for subtable in font.getLookupSubtables(lookup):
                # Hebrew and Arabic are kerned by pairs instead
                if not font.isKerningClass(subtable):
                    continue
                firsts, seconds, offsets = font.getKerningClass(subtable)
                lookups[-1].append((
                    {name: i for i, names in enumerate(firsts) for name in names or ()},
                    {name: i for i, names in enumerate(seconds) for name in names or ()},
                    offsets, len(seconds)))

    def kerning(first, second):
        total = 0
        for subtables in lookups:
            for firsts, seconds, offsets, columns in subtables:
                if first in firsts:
                    # Only the first subtable that has the glyph counts.
                    total += offsets[firsts[first] * columns + seconds.get(second, 0)]
                    break
        return total
    return kerning

def kerning_problems(font):
    """Checks T and Y next to small letters."""
    kerning = read_kerning(font)
    font.selection.all()
    font.unlinkReferences()
    bounds = {}

    def slices(name):
        # Left and right edges of a glyph, in slices of 20 units
        if name not in bounds:
            _, bottom, _, top = font[name].boundingBox()
            edges = {y: font[name].foreground.xBoundsAtY(y, y + 20)
                     for y in range(int(bottom) // 20 * 20, int(top) + 1, 20)}
            bounds[name] = {y: edge for y, edge in edges.items() if edge}
        return bounds[name]

    def gap(first, second):
        # The smallest distance at the same height, which slanting doesn't change
        left, right = slices(first), slices(second)
        return (font[first].width + kerning(first, second)
                + min(right[y][0] - left[y][1] for y in left.keys() & right.keys()))

    # Tall letters, such as d, aren't kerned with T and Y.
    accented = []
    for glyph in font.glyphs():
        letters = unicodedata.normalize("NFD", chr(max(glyph.unicode, 0)))
        if len(letters) > 1 and letters[0] in "acegijmnopqrsuvwxyz":
            accented.append(glyph.glyphname)

    for capital in "TY":
        after, before = gap(capital, "o"), gap("o", capital)
        if abs(after - before) > 30:
            yield "%s is uneven in o%so: %d before, %d after" % (
                capital, capital, before, after)
        for letter in accented:
            for pair in (capital, letter), (letter, capital):
                if gap(*pair) < 20:
                    yield "%s and %s are too close" % pair

    # The caron of these letters looks like an apostrophe on their right.
    for letter in "dcaron", "lcaron", "tcaron", "Lcaron":
        for glyph in font.glyphs():
            if (0x20 < glyph.unicode < 0x180 and glyph.unicode != 0xAD
                    and slices(letter).keys() & slices(glyph.glyphname).keys()
                    and gap(letter, glyph.glyphname) < 20):
                yield "%s and %s are too close" % (letter, glyph.glyphname)

    # Catalan always has another l after this one.
    if gap("ldot", "l") < 20:
        yield "ldot and l are too close"

    # These letters ran into each other, as in everywhere, KAYAK and MARKT.
    for first, second in "ry", "rv", "yw", "vv", "KA", "KT", "TT", "VV", "fV", "qj":
        if gap(first, second) < 10:
            yield "%s and %s are too close" % (first, second)

def problems(path, version):
    font = fontforge.open(path)
    names = {key: value for lang, key, value in font.sfnt_names
             if lang == "English (US)"}

    # DensusSans-BoldItalic.ttf => Densus Sans, Bold Italic
    family, _, style = os.path.basename(path)[:-len(".ttf")].partition("-")
    spaced = lambda name: re.sub("(?<=[a-z])(?=[A-Z])", " ", name)
    for key, expected in (("Family", spaced(family)),
                          ("SubFamily", spaced(style) or "Regular"),
                          ("Version", "Version " + version)):
        if names.get(key) != expected:
            yield "%s is %r, not %r" % (key, names.get(key), expected)

    # Without ttfautohint's program, FreeType 2.14 changes shapes and widths.
    if not font.getTableData("fpgm"):
        yield "not hinted by ttfautohint"

    # FontForge adds .null, a glyph without a width, which is never shown.
    if family == "DensusMono":
        widths = {glyph.width for glyph in font.glyphs()
                  if glyph.glyphname != ".null"}
        if len(widths) != 1:
            yield "characters have different widths: %s" % sorted(widths)
    else:
        yield from kerning_problems(font)

    font.close()

version, paths = sys.argv[1], sys.argv[2:]
failed = not paths
for path in paths:
    found = list(problems(path, version))
    print("%s: %s" % (path, "; ".join(found) or "OK"))
    failed = failed or bool(found)
sys.exit(failed)
