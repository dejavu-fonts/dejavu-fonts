#!/usr/bin/env fontforge
# Checks the built TTF files for mistakes that don't break the build.
# usage:
#   fontforge -lang=py -script check-ttf.py VERSION *.ttf
import fontforge, os, re, sys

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

    font.close()

version, paths = sys.argv[1], sys.argv[2:]
failed = not paths
for path in paths:
    found = list(problems(path, version))
    print("%s: %s" % (path, "; ".join(found) or "OK"))
    failed = failed or bool(found)
sys.exit(failed)
