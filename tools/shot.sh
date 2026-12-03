#!/bin/bash
# tools/shot.sh <prg> <cycles> <png>  – startet das Programm in VICE und macht ein Bildschirmfoto
R=${ROMS:-/home/claude/openroms/bin}
timeout 300 xvfb-run -a x64sc -default -kernal $R/kernal_generic.rom -basic $R/basic_generic.rom -chargen $R/chargen_openroms.rom \
  -sounddev dummy -warp -limitcycles $2 -exitscreenshot $3 -autostartprgmode 1 $1 >/dev/null 2>&1
