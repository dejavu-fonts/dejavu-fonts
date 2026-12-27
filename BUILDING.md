Building
--------

### Prerequisites

To build these fonts, you will need:

* [FontForge][1], installable on Debian through the `fontforge` package:

  ~~~shell
  sudo apt-get install software-properties-common
  sudo add-apt-repository ppa:fontforge/fontforge
  sudo apt-get update
  sudo apt-get install fontforge
  ~~~

  macOS users can install using [Homebrew][2]:

  ~~~shell
  brew install fontforge
  ~~~

  Fedora users should run the following command as root:

  ~~~shell
  yum install fontforge
  ~~~

  See FontForge's [installation docs][3] for more info.


* [Perl][4], with the [`Font::TTF`][5] and [`IO::String`][6] modules
  installed:

  ~~~shell
  cpan Font::TTF IO::String
  ~~~

  Debian users can install this with the `libfont-ttf-perl` package.

  macOS users may need to install as root if they encounter
  permission problems.


* GNU-compatible [Make][7], installable through Debian package `make`.

  macOS users who have installed XCode's CLI utils should already
  have `make` available.


### Generating TrueType files

To generate each font without subsetting:

~~~console
$ make  full-ttf
~~~

To generate each font with only a specific subset of glyphs:
~~~console
$ make  lgc-ttf    # LGC (Latin-Greek-Cyrillic) subset
$ make  sans-ttf   # Generate DensusSans only (no serif fonts)
~~~


### Building from source

To generate each TTF file from its source data:

1. Download a copy of the latest Unicode annexes to this project's
   [`resources`](./resources) directory:

   ~~~shell
   wget -P resources \
       http://www.unicode.org/Public/UNIDATA/UnicodeData.txt \
       http://www.unicode.org/Public/UNIDATA/Blocks.txt
   ~~~~

2. Checkout the current fc-lang orthographies from the
   [`fontconfig`][8] repository:

   ~~~shell
   git clone \
     https://gitlab.freedesktop.org/fontconfig/fontconfig.git \
     ~/repos/fontconfig
   ~~~

3. Symlink to the appropriate folder:

   ~~~shell
   ln -s ~/repos/fontconfig/fc-lang resources/fc-lang
   ~~~

4. Finally, run `make` with its default target (without any arguments):

   ~~~shell
   make
   ~~~


### Automatic builds

GitHub Actions builds all packages for every pull request and every push to
`master`. They can be downloaded from the workflow run as `densus-fonts`.

To make a release:

1. Set the new version in the [`Makefile`](./Makefile) (`VERSION`) and in
   [`README.md`](./README.md), and list its changes at the top of
   [`NEWS`](./NEWS), under a line such as `Densus 1.1`.
2. Once this is on `master`, a draft release with all packages shows up on the
   GitHub releases page. Its notes come from `NEWS`. Every later push to
   `master` updates the draft, so change `NEWS` instead of editing the notes.
3. Publish the draft. This also creates the tag, such as `v1.1`.

Pushes to `master` don't change a version that is already published.


[1]: https://fontforge.github.io/en-US/
[2]: https://brew.sh/
[3]: http://designwithfontforge.com/en-US/Installing_Fontforge.html
[4]: https://www.perl.org/
[5]: https://metacpan.org/release/Font-TTF/
[6]: https://metacpan.org/pod/IO::String
[7]: http://www.gnu.org/software/make/manual/make.html
[8]: https://wiki.freedesktop.org/www/Software/fontconfig/
