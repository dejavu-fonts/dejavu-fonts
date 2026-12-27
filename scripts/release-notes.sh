#!/bin/sh
# Print the release notes of a version, in Markdown, from its section in NEWS.
# Usage: release-notes.sh VERSION [NEWS]
set -eu

version=$1
news=${2:-NEWS}

# A section starts with a line such as "Densus 1.0" or "Densus 1.0, based on..."
# and ends at the next line that is not part of a list. Wrapped lines are joined,
# since GitHub keeps line breaks in release notes.
changes=$(awk -v version="$version" '
	!found {
		found = ($1 == "Densus" && ($2 == version || $2 == version ","))
		next
	}
	/^[^* ]/ { exit }
	/^\*/ { if (item != "") print item; item = $0; next }
	NF { sub(/^ +/, ""); item = item " " $0 }
	END { if (item != "") print item }
' "$news")

if [ -z "$changes" ]; then
	echo "No changes listed for Densus $version in $news" >&2
	exit 1
fi

cat <<END
## Changes

$changes

## Downloads

Get the \`.zip\` or the \`.tar.bz2\` file of a package, they have the same content.

* \`densus-fonts-ttf-$version\`: all fonts, the one to get if unsure
* \`densus-lgc-fonts-ttf-$version\`: smaller fonts with only the Latin, Greek and Cyrillic scripts
* \`densus-sans-ttf-$version\`: only Densus Sans, in its regular style
* \`densus-fonts-$version\`: FontForge sources
END
