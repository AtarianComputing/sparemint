#!/bin/bash
# Build the SpareMiNT 2 base and network sets in dependency order. Libraries (specs that
# loop over ALL_CPUS) are built as cross packages first, so later packages
# can link against them. Usage: WORK=~/atari-work spm-buildall.sh [NAME...]
: "${WORK:?set WORK}"
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
RPMINT=${RPMINT:-$WORK/src/rpmint}
BASE="filesystem
zlib bzip2 xz zstd libiconv gettext libiconv ncurses readline expat popt lua53 sqlite3
gmp mpfr libgpg-error libgcrypt libbeecrypt db libunistring libxml2 libidn2 libpsl
openssl c-ares nghttp2 libssh2 libmetalink libarchive curl wget
bash bash44 coreutils sed grep gawk findutils gzip tar cpio patch make file
unzip zip pkgconf info tree elfutils rpm"
# network set: user tables, TLS root certificates, FTP client, SSH
NET="setup ca-certificates tnftp openssh mintnet-tools"
# boot set: init (MiNTOS), getty, login and account tools
BOOT="mintos mingetty shadow"
# Thorsten Otto's other ported specs (a few with fixes in specs/), in dependency
# order: tools, GEM libraries, image and audio libraries, man pages, SDL 1.2,
# video codecs, more tools
EXTRA="m4 bison flex autoconf-archive diffutils dosfstools lha rhash ninja libuv
isl mpc libffi glib libedit dash slang newt fribidi libxml opkg gnucobol
cflib gemlib ldg windom fdlibm freetype ctris mtm ping traceroute
jpeg libpng tiff lcms2 libexif libyuv povray
groff less man help2man
libogg opus libvorbis libtheora flac libmad mpg123 lame libsndfile vorbis-tools a52dec
faad2 mp4v2 mpeg_lib libmikmod libxmp asap
freetype2 libwebp giflib pixman graphite2 libwmf aalib ImageMagick
SDL SDL_image SDL_mixer SDL_net SDL_sound SDL_ttf SDL_gfx smpeg physfs
libaacplus fdk-aac x264 libaom pth openh264
autoconf automake chkconfig p7zip zoo arc dhcp gdbm libassuan libksba mksh
nano rsync e2fsprogs sudo psmisc procps-ng git perl
minicom arj timezone
which time bc ed units util-linux dialog vim inetutils lynx sysklogd cronie logrotate
screen ctags indent gnupg figlet lrzsz zsh joe hexedit diffstat gperf dos2unix mutt libtool
pcre2 lzo cflow cproto netcat sharutils sox lzip
glib2 mc python3 tcsh sl moon-buggy rcs byacc gifsicle ncftp
ghostscript links cvs tin mtools ncdu antiword
mintbin mintlib binutils gcc gdb cmake tcl ccache tidy procmail fetchmail gc w3m thttpd portmap unfs3 libpcap tcpdump psutils recode bsd-games ispell rpm-build-sparemint"
# the base system once more for the 68000, without an FPU. These use the
# libraries built above, so they come last
SET68000="zlib bzip2 xz zstd ncurses readline expat popt gettext libiconv lua53
sqlite3 db elfutils openssl c-ares nghttp2 libssh2 libidn2 libpsl libxml2
mintnet-tools bash dash coreutils sed grep gawk findutils diffutils gzip tar cpio patch file
unzip zip pkgconf info tree which time bc less nano vim perl rpm
curl wget openssh tnftp inetutils shadow sudo mintos mingetty
e2fsprogs util-linux procps-ng psmisc sysklogd cronie logrotate"
# --list: print the build order (for tools/check-order.py)
[ "${1:-}" = --list ] && { echo $BASE $NET $BOOT $EXTRA; exit 0; }
# NAME@68000 is NAME built for the 68000
list=${*:-$BASE $NET $BOOT $EXTRA $(printf '%s@68000 ' $SET68000)}
ok=""; bad=""
rm -f "$WORK/spm-build/reuse-state.json"      # for SPM_REUSE (tools/reuse.py)
for p in $list; do
	n=${p%@68000}
	spec=$RPMINT/www/rpm/SPECS/$n.spec
	[ -f "$REPO/specs/$n.spec" ] && spec=$REPO/specs/$n.spec
	if grep -q 'CPU in \${ALL_CPUS}' "$spec"; then cpus="cross 020"; else cpus="020"; fi
	[ "$n" = "$p" ] || cpus=000
	echo "=== $n ($cpus) $(date +%T)"
	if bash "$HERE/spm-rpmbuild.sh" "$n" $cpus; then ok="$ok $p"; else bad="$bad $p"; fi
done
echo "=== built:$ok"
echo "=== FAILED:$bad"
