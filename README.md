Densus fonts
------------

Densus is a font family based on
[DejaVu fonts](https://dejavu-fonts.github.io/) 2.37, which are in turn based upon
[Bitstream Vera](http://gnome.org/fonts/) v1.10.
Some characters come from the Arev fonts by Tavmjong Bah.

Densus is geared towards vertically oriented screens, such as those of mobile phones,
where horizontal space is at a premium. Its letters are 5 to 15% narrower than those
of DejaVu, depending on the style.

<p align="center">
  <img src="images/phone.png" width="396"
       alt="A web page with text and terminal commands on a Linux phone running Phosh, set in Densus Sans, Serif and Mono">
</p>


### Available fonts
Densus Sans, Densus Serif and Densus Mono (monospaced), each in Regular, Bold,
Italic and Bold Italic.


### Installation
Download the `densus-fonts-ttf` package from the
[latest release](https://github.com/dumol/densus/releases/latest).
On Linux, unpack it and copy the fonts to your home folder:

~~~shell
unzip densus-fonts-ttf-*.zip
mkdir -p ~/.local/share/fonts
cp densus-fonts-ttf-*/ttf/*.ttf ~/.local/share/fonts
fc-cache -f
~~~

To use them for the interface and the terminal in GNOME and Phosh:

~~~shell
gsettings set org.gnome.desktop.interface font-name 'Densus Sans 11'
gsettings set org.gnome.desktop.interface monospace-font-name 'Densus Mono 11'
~~~


### More information
* [`NEWS`](./NEWS): the changes in each version
* [`BUILDING.md`](./BUILDING.md): how to build the fonts from their sources, which are
  SFD files (Spline Font Database from [FontForge](https://fontforge.github.io/))
* [`status.txt`](./status.txt): the characters in the fonts, and the version that added each
* [`AUTHORS`](./AUTHORS): everyone who contributed
* [`LICENSE`](./LICENSE): the license terms
