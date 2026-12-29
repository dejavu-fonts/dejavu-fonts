# Reads the kerning of a font, and makes the old-style kern table from it.
import struct

# The kern table is only for old apps. It has room for this many pairs, while the
# GPOS table has up to 60,000. When not all pairs fit, the first of these groups
# of characters go first, and in a group, pairs with a character of ASCII.
# Phonetic, historic and similar letters are left out.
MAX_PAIRS = 10920
GROUPS = (
    # The usual letters of each script, with digits and punctuation
    ((0x20, 0x17F), (0x218, 0x21B), (0x386, 0x3CE), (0x400, 0x52F), (0x531, 0x6FF),
     (0x7C0, 0x7FF), (0xE80, 0xEFF), (0x10A0, 0x10FF), (0x1400, 0x169F),
     (0x2010, 0x203A), (0x20A0, 0x20BF), (0x2C80, 0x2D7F), (0xA4D0, 0xA4FF),
     (0xFB13, 0xFEFF), (0x10300, 0x1032F)),
    # Polytonic Greek, then Vietnamese
    ((0x370, 0x3FF), (0x1F00, 0x1FFF)),
    ((0x1EA0, 0x1EF9),),
)

def read_kerning(font):
    """Returns the kerning of all pairs of glyphs, by their names from left to right."""
    kerning = {}
    for lookup in font.gpos_lookups:
        kind, flags, features = font.getLookupInfo(lookup)
        if kind != "gpos_pair" or "kern" not in [feature[0] for feature in features]:
            continue
        done = set()
        for subtable in font.getLookupSubtables(lookup):
            if not font.isKerningClass(subtable):
                # In Hebrew and Arabic, the first letter is on the right.
                step = -1 if "right_to_left" in flags else 1
                for glyph in font.glyphs():
                    for pair in glyph.getPosSub(subtable):
                        key = (glyph.glyphname, pair[2])[::step]
                        kerning[key] = kerning.get(key, 0) + pair[5]
                continue
            firsts, seconds, offsets = font.getKerningClass(subtable)
            for i, names in enumerate(firsts):
                # Only the first subtable that has the glyph counts.
                names = [name for name in names or () if name not in done]
                done.update(names)
                for j, others in enumerate(seconds):
                    offset = offsets[i * len(seconds) + j]
                    if offset:
                        for first in names:
                            for second in others or ():
                                key = first, second
                                kerning[key] = kerning.get(key, 0) + offset
    return {pair: offset for pair, offset in kerning.items() if offset}

def group(glyph):
    """Returns the number of the group that a glyph is in, or None."""
    code = glyph.unicode
    if code < 0 and glyph.glyphname.startswith("uni"):
        # Joined forms of Arabic letters, such as uni06AB.fina
        try:
            code = int(glyph.glyphname[3:].partition(".")[0], 16)
        except ValueError:
            pass
    for number, ranges in enumerate(GROUPS):
        if any(start <= code <= end for start, end in ranges):
            return number
    return None

def kern_table(font):
    """Returns the kern table of a TTF file opened in FontForge."""
    ids = {glyph.glyphname: glyph.originalgid for glyph in font.glyphs()}
    groups = {glyph.glyphname: group(glyph) for glyph in font.glyphs()}
    pairs = []
    for (first, second), offset in read_kerning(font).items():
        if groups[first] is not None and groups[second] is not None:
            ascii = any(0 < font[name].unicode < 0x80 for name in (first, second))
            pairs.append((max(groups[first], groups[second]), not ascii, -abs(offset),
                          ids[first], ids[second], offset))
    pairs = sorted(pair[3:] for pair in sorted(pairs)[:MAX_PAIRS])

    count = len(pairs)
    power = count.bit_length() - 1
    return (struct.pack(">HH", 0, 1)
            + struct.pack(">HHH", 0, 14 + 6 * count, 1)
            + struct.pack(">HHHH", count, 6 << power, power, 6 * count - (6 << power))
            + b"".join(struct.pack(">HHh", *pair) for pair in pairs))
