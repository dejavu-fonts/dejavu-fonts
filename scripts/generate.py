#!/usr/bin/env fontforge
# $Id: generate.py 1902 2007-06-21 23:44:12Z apanov $

# script file for FontForge for TTF generation
# usage:
#   mkdir generated
#   chmod +x generate.pe
#   ./generate.pe *.sfd
import fontforge, sys;
required_version = "20080330"

# font generation flags:
#   omit-instructions => do not include TT instructions
#   - this one is important because the outlines were narrowed after they were
#     instructed, so the instructions do not fit them
#   opentype          => include OpenType tables
#   glyph-comments    => generate a 'PfEd' table and store glyph comments
#   glyph-colors      => generate a 'PfEd' table and store glyph colors
#   old-kern          => generate old fashioned kern tables.
#   - this one is important because it generates correct kerning tables for legacy 
#     applications
gen_flags = ("omit-instructions", "opentype", "glyph-comments", "glyph-colors", "old-kern")

if fontforge.version() < required_version:
  print ("Your version of FontForge is too old - %s or newer is required" % (required_version));
# FoundryName is not used in TTF generation
fontforge.setPrefs("FoundryName", "Densus");
# first 4 characters of TTFFoundry are used for achVendId
fontforge.setPrefs("TTFFoundry", "Densus")
i = 1
while i < len(sys.argv):
  font=fontforge.open(sys.argv[i]);
  fontname = "generated/" + font.fontname + ".ttf";
  font.generate(fontname,"",gen_flags);
  font.close();
  i += 1;
