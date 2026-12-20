#!/bin/sh
#
# To use this filter with less, define LESSOPEN:
# export LESSOPEN="|/usr/bin/lesspipe.sh %s"
# (/etc/profile.d/less.sh does that)

lesspipe() {
  case "$1" in
  *.tar) tar tvvf "$1" 2>/dev/null ;; # View contents of .tar and .tgz files
  *.tgz|*.tar.gz|*.tar.Z|*.tar.z) tar tzvvf "$1" 2>/dev/null ;;
  *.tar.bz2|*.tbz2) bzip2 -dc "$1" | tar tvvf - 2>/dev/null ;;
  *.tar.xz|*.txz) xz -dc "$1" | tar tvvf - 2>/dev/null ;;
  *.Z|*.z|*.gz) gzip -dc "$1" 2>/dev/null ;; # View compressed files correctly
  *.bz2) bzip2 -dc "$1" 2>/dev/null ;;
  *.xz) xz -dc "$1" 2>/dev/null ;;
  *.zip) unzip -l "$1" 2>/dev/null ;;
  *.rpm) rpm -qpivl "$1" 2>/dev/null ;; # view contents of .rpm files
  *.1|*.2|*.3|*.4|*.5|*.6|*.7|*.8|*.9|*.n|*.man) # groff source
    case `file -L "$1"` in
    *troff*) groff -s -p -t -e -Tascii -mandoc "$1" ;;
    esac ;;
  esac
}

lesspipe "$1"
