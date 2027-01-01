.PHONY: all check test munge full ttf full-ttf sans-ttf status dist full-dist norm check-harder pre-patch clean

# Release version
VERSION = 1.3.1
# Snapshot version
SNAPSHOT =
# Initial source directory, assumed read-only
SRCDIR  = src
# Directory where temporary files live
TMPDIR  = tmp
# Directory where final files are created
BUILDDIR  = build
# Directory where final archives are created
DISTDIR = dist

# Release layout
FONTCONFDIR = fontconfig
DOCDIR = .
SCRIPTSDIR = scripts
TTFDIR = ttf
RESOURCEDIR = resources

ifeq "$(SNAPSHOT)" ""
ARCHIVEVER = $(VERSION)
else
ARCHIVEVER = $(VERSION)-$(SNAPSHOT)
endif

FULLARCHIVE = densus-fonts-ttf-$(ARCHIVEVER)

OLDSTATUS   = $(DOCDIR)/status.txt
BLOCKS      = $(RESOURCEDIR)/Blocks.txt
UNICODEDATA = $(RESOURCEDIR)/UnicodeData.txt
FC-LANG     = $(RESOURCEDIR)/fc-lang

GENERATE    = fontforge -lang=py -script $(SCRIPTSDIR)/generate.py
UNICOVER    = $(SCRIPTSDIR)/unicover.pl
LANGCOVER   = $(SCRIPTSDIR)/langcover.pl
STATUS	    = $(SCRIPTSDIR)/status.pl
PROBLEMS    = $(SCRIPTSDIR)/problems.pl
NORMALIZE   = $(SCRIPTSDIR)/sfdnormalize.pl

# Symbols are not hinted, so that box drawing characters still join. Letters keep
# their height and stroke thickness, as with FreeType's own light hinting.
TTFAUTOHINT = ttfautohint --no-info --fallback-scaling --increase-x-height=0 \
	--stem-width-mode=nsn

SRC      := $(wildcard $(SRCDIR)/*.sfd)
SFDFILES := $(patsubst $(SRCDIR)/%, %, $(SRC))
FULLSFD  := $(patsubst $(SRCDIR)/%.sfd, $(TMPDIR)/%.sfd, $(SRC))
NORMSFD  := $(patsubst %, %.norm, $(FULLSFD))
FULLTTF  := $(patsubst $(TMPDIR)/%.sfd, $(BUILDDIR)/%.ttf, $(FULLSFD))

FONTCONF := $(wildcard $(FONTCONFDIR)/*.conf)

STATICDOC := $(addprefix $(DOCDIR)/, AUTHORS LICENSE NEWS README.md)
GENDOCFULL = unicover.txt langcover.txt status.txt

all : full

$(TMPDIR)/%.sfd: $(SRCDIR)/%.sfd
	@echo "[1] $< => $@"
	install -d $(dir $@)
	sed "s@\(Version:\? \)\(0\.[0-9]\+\.[0-9]\+\|[1-9][0-9]*\.[0-9]\+\)@\1$(VERSION)@" $< > $@
	touch -r $< $@

$(BUILDDIR)/%.ttf: $(TMPDIR)/%.sfd
	@echo "[2] $< => $@"
	install -d $(dir $@)
	$(GENERATE) $<
	$(TTFAUTOHINT) $<.ttf $@
	$(RM) $<.ttf
	touch -r $< $@

$(BUILDDIR)/status.txt: $(FULLSFD)
	@echo "[3] => $@"
	install -d $(dir $@)
	$(STATUS) $(VERSION) $(OLDSTATUS) $(FULLSFD) > $@

$(BUILDDIR)/unicover.txt: $(patsubst %, $(TMPDIR)/%.sfd, DensusSans DensusSerif DensusMono)
	@echo "[4] => $@"
	install -d $(dir $@)
	$(UNICOVER) $(UNICODEDATA) $(BLOCKS) \
	            $(TMPDIR)/DensusSans.sfd "Sans" \
	            $(TMPDIR)/DensusSerif.sfd "Serif" \
	            $(TMPDIR)/DensusMono.sfd "Mono" > $@

$(BUILDDIR)/langcover.txt: $(patsubst %, $(TMPDIR)/%.sfd, DensusSans DensusSerif DensusMono)
	@echo "[5] => $@"
	install -d $(dir $@)
ifeq "$(FC-LANG)" ""
	touch $@
else
	$(LANGCOVER) $(FC-LANG) \
	             $(TMPDIR)/DensusSans.sfd "Sans" \
	             $(TMPDIR)/DensusSerif.sfd "Serif" \
	             $(TMPDIR)/DensusMono.sfd "Mono" > $@
endif

$(TMPDIR)/$(FULLARCHIVE): full
	@echo "[6] => $@"
	install -d -m 0755 $@/$(TTFDIR)
	install -d -m 0755 $@/$(FONTCONFDIR)
	install -d -m 0755 $@/$(DOCDIR)
	install -p -m 0644 $(FULLTTF) $@/$(TTFDIR)
	install -p -m 0644 $(FONTCONF) $@/$(FONTCONFDIR)
	install -p -m 0644 $(addprefix $(BUILDDIR)/, $(GENDOCFULL)) \
	                   $(STATICDOC) $@/$(DOCDIR)

$(DISTDIR)/%.zip: $(TMPDIR)/%
	@echo "[7] => $@"
	install -d $(dir $@)
	(cd $(TMPDIR); zip -rv $(abspath $@) $(notdir $<))

%.sfd.norm: %.sfd
	@echo "[8] $< => $@"
	$(NORMALIZE) $<
	touch -r $< $@

check : $(NORMSFD)
	for sfd in $^ ; do \
	echo "[9] Checking $$sfd" ;\
	$(PROBLEMS)  $$sfd ;\
	done

test : $(FULLTTF)
	fontforge -lang=py -script $(SCRIPTSDIR)/check-ttf.py $(VERSION) $^

munge: $(NORMSFD)
	for sfd in $(SFDFILES) ; do \
	echo "[10] $(TMPDIR)/$$sfd.norm => $(SRCDIR)/$$sfd" ;\
	cp $(TMPDIR)/$$sfd.norm $(SRCDIR)/$$sfd ;\
	done

full : $(FULLTTF) $(addprefix $(BUILDDIR)/, $(GENDOCFULL))

ttf : full-ttf sans-ttf

full-ttf : $(FULLTTF)

sans-ttf: $(BUILDDIR)/DensusSans.ttf

status : $(addprefix $(BUILDDIR)/, $(GENDOCFULL))

dist : full-dist

full-dist : $(DISTDIR)/$(FULLARCHIVE).zip

norm : $(NORMSFD)

check-harder : clean check

pre-patch : munge clean

clean :
	$(RM) -r $(TMPDIR) $(BUILDDIR) $(DISTDIR)
