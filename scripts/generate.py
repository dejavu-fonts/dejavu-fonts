#!/usr/bin/env fontforge
# Makes a TTF file, such as DensusSans.sfd.ttf, from each source file.
# usage:
#   fontforge -lang=py -script generate.py *.sfd
import fontforge, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import kerning

# font generation flags:
#   omit-instructions => do not include TT instructions
#   - this one is important because glyphs copied from DejaVu may have
#     instructions, which do not fit the narrowed outlines
#   opentype          => include OpenType tables
#   PfEd-comments     => generate a 'PfEd' table and store glyph comments
#   PfEd-colors       => generate a 'PfEd' table and store glyph colors
# FontForge's own kern table (old-kern) isn't used, since it has all pairs, and
# only one of the values of pairs that are in several lookups.
gen_flags = ("omit-instructions", "opentype", "PfEd-comments", "PfEd-colors")

# FoundryName is not used in TTF generation
fontforge.setPrefs("FoundryName", "Densus")
# first 4 characters of TTFFoundry are used for achVendId
fontforge.setPrefs("TTFFoundry", "Densus")

for path in sys.argv[1:]:
    font = fontforge.open(path)
    output = path + ".ttf"
    font.generate(output, "", gen_flags)
    if any(font.getLookupInfo(lookup)[0] == "gpos_pair" for lookup in font.gpos_lookups):
        # The table needs the glyph numbers, which are only known from the TTF file.
        generated = fontforge.open(output)
        font.setTableData("kern", kerning.kern_table(generated))
        generated.close()
        font.generate(output, "", gen_flags)
    font.close()
