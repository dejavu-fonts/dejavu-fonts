#!/usr/bin/env fontforge
# Checks the built TTF files for mistakes that don't break the build.
# usage:
#   fontforge -lang=py -script check-ttf.py VERSION *.ttf
import bisect, fontforge, math, os, re, struct, sys, unicodedata
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from kerning import read_kerning

# Common punctuation that isn't in ASCII, without dashes
PUNCTUATION = {ord(sign) for sign in "«»‘’‚‛“”„‟†‡…‰′″‹›€"}

def old_kerning(path):
    """Reads the pairs of the old-style kern table, by glyph number."""
    with open(path, "rb") as file:
        data = file.read()
    for i in range(struct.unpack_from(">H", data, 4)[0]):
        tag, _, start, _ = struct.unpack_from(">4sLLL", data, 12 + 16 * i)
        if tag == b"kern":
            count = struct.unpack_from(">H", data, start + 10)[0]
            pairs = struct.iter_unpack(">HHh", data[start + 18:start + 18 + 6 * count])
            return {pair[:2]: pair[2] for pair in pairs}
    return {}

def scripts(font):
    """Lists the letters of each script, and what can be next to them."""
    letters, others = {}, []
    for glyph in font.glyphs():
        category = unicodedata.category(chr(max(glyph.unicode, 0)))
        if 0x20 < glyph.unicode < 0x7F and not chr(glyph.unicode).isalpha():
            if glyph.unicode != 0x5F:
                others.append(glyph.glyphname)
        elif glyph.unicode in PUNCTUATION:
            others.append(glyph.glyphname)
        # Arabic, N'Ko and Ogham letters are joined, and so is Lao am.
        # Math letters are spaced by the MATH table.
        elif (glyph.unicode > 0 and category[0] in "LN" and glyph.unicode != 0xEB3
                and glyph.script not in ("DFLT", "arab", "nko ", "ogam", "math")):
            letters.setdefault(glyph.script, []).append(glyph.glyphname)
    for script, names in letters.items():
        # Numbers in Hebrew are written in the other direction, on their own.
        yield names, [name for name in others if script != "hebr"
                      or unicodedata.bidirectional(chr(font[name].unicode)) == "ON"]

def script_problems(font):
    """Checks that nothing is only listed under the scripts that Qt 5.6 ignores."""
    # Qt 5.6, used by Sailfish OS, takes these scripts from DFLT. These features
    # are always on, unless they are only for some languages.
    for lookup in font.gsub_lookups + font.gpos_lookups:
        for tag, scripts in font.getLookupInfo(lookup)[2]:
            used = {script for script, languages in scripts if "dflt" in languages}
            if (tag in ("ccmp", "liga", "kern", "mark", "mkmk")
                    and used & {"latn", "grek", "cyrl"} and "DFLT" not in used):
                yield "%s is not in the DFLT script" % lookup

def kerning_problems(font, path):
    """Checks pairs that are easy to get wrong."""
    pairs = read_kerning(font)
    kerning = lambda first, second: pairs.get((first, second), 0)

    # Old apps only read the kern table, which has the common pairs.
    ids = {glyph.glyphname: glyph.originalgid for glyph in font.glyphs()}
    old = old_kerning(path)
    new = {(ids[first], ids[second]): offset for (first, second), offset in pairs.items()}
    firsts = {first for first, _ in old}
    kerned = {glyph.script for glyph in font.glyphs() if glyph.originalgid in firsts}
    if not old.items() <= new.items() or not {"latn", "grek", "cyrl"} <= kerned:
        yield "the kern table doesn't match the GPOS table"

    font.selection.all()
    font.unlinkReferences()
    slant = math.tan(math.radians(font.italicangle))
    bounds = {}

    def slices(name):
        # Left and right edges of a glyph every 10 units, without the slant
        if name not in bounds:
            _, bottom, _, top = font[name].boundingBox()
            edges = {y: font[name].foreground.xBoundsAtY(y)
                     for y in range(int(bottom) // 10 * 10, int(top) + 1, 10)}
            bounds[name] = {y: (edge[0] + y * slant, edge[1] + y * slant)
                            for y, edge in edges.items() if edge}
        return bounds[name]

    def gap(first, second):
        # The smallest distance at the same height
        left, right = slices(first), slices(second)
        return (font[first].width + kerning(first, second)
                + min((right[y][0] - left[y][1] for y in left.keys() & right.keys()),
                      default=math.inf))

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

    # V and W are kerned with all small letters of about the same shape.
    for capital in "VW":
        for like, letters in ("o", "cegq"), ("r", "mnp"):
            for letter in letters:
                if abs(kerning(capital, letter) - kerning(capital, like)) > 30:
                    yield "%s%s isn't kerned like %s%s" % (capital, letter, capital, like)

    # So are these capitals in Sans. Not all of them are kerned with e and o.
    if "Sans" in path:
        for capital in "KRX":
            for like, letters in ("o", "cdegq"), ("y", "vw"):
                for letter in letters:
                    if (not kerning(capital, letter)
                            or abs(kerning(capital, letter) - kerning(capital, like)) > 100):
                        yield "%s%s isn't kerned like %s%s" % (capital, letter, capital, like)
        for pair in "Av", "Aw", "Ay", "Cv", "Cw", "Cy", "Lt", "Lv", "Lw", "Ly":
            if kerning(*pair) >= 0:
                yield "%s%s isn't kerned" % tuple(pair)
        # Ky and Ly looked tighter than Kv and Lv.
        for capital in "CKL":
            if abs(kerning(capital, "v") - kerning(capital, "y")) > 10:
                yield "%sv and %sy aren't kerned alike" % (capital, capital)
        for like, others in ("A", (0x391, 0x410)), ("K", (0x39A, 0x41A)), ("X", (0x3A7, 0x425)):
            for other in others:
                letter = font[0x3BF if other < 0x400 else 0x43E].glyphname
                other = font[other].glyphname
                if abs(kerning(other, letter) - kerning(like, "o")) > 30:
                    yield "%s isn't kerned like %s" % (other, like)

    # Greek and Cyrillic capitals are kerned like Latin ones of the same shape.
    for capital, others in ("T", (0x3A4, 0x422)), ("Y", (0x3A5, 0x423)):
        for other in others:
            letter = font[0x3BF if other < 0x400 else 0x43E].glyphname
            other = font[other].glyphname
            if (kerning(other, letter), kerning(letter, other)) != (
                    kerning(capital, "o"), kerning("o", capital)):
                yield "%s isn't kerned like %s" % (other, capital)

    # The bars of r and t almost touched in Kart.
    if gap("r", "t") < 65:
        yield "r and t are too close"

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

    # No other characters may touch. Most are too far apart to need a closer look.
    touching = set()
    for letters, others in scripts(font):
        names = [name for name in letters + others if slices(name)]
        left = {name: min(edge[0] for edge in slices(name).values()) for name in names}
        right = {name: font[name].width - max(edge[1] for edge in slices(name).values())
                 for name in names}
        by_left = sorted(names, key=left.get)
        lefts = [left[name] for name in by_left]
        near = {(first, second) for first in names
                for second in by_left[:bisect.bisect_right(lefts, -right[first])]}
        near.update(pair for pair, offset in pairs.items()
                    if offset < 0 and pair[0] in right and pair[1] in left)
        touching.update(pair for pair in near if gap(*pair) <= 0)
    if touching:
        yield "%d pairs touch, such as %s" % (len(touching), ", ".join(
            "%s and %s" % pair for pair in sorted(touching, key=lambda pair: gap(*pair))[:5]))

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

    yield from script_problems(font)

    # FontForge adds .null, a glyph without a width, which is never shown.
    if family == "DensusMono":
        widths = {glyph.width for glyph in font.glyphs()
                  if glyph.glyphname != ".null"}
        if len(widths) != 1:
            yield "characters have different widths: %s" % sorted(widths)
    else:
        yield from kerning_problems(font, path)

    font.close()

version, paths = sys.argv[1], sys.argv[2:]
failed = not paths
for path in paths:
    found = list(problems(path, version))
    print("%s: %s" % (path, "; ".join(found) or "OK"))
    failed = failed or bool(found)
sys.exit(failed)
