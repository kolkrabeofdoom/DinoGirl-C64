# Adventures of the Dino Girl – C64
#
#   make          baut build/dinogirl.prg und build/dinogirl.d64
#   make data     erzeugt src/data.h aus dem Browserspiel neu
#   make run      startet in VICE

OSCAR64 ?= oscar64
X64 ?= x64sc
DINO ?= ../dino-girl
OFLAGS ?= -n -O2

all: build/dinogirl.d64

build:
	mkdir -p build

# Level und Musik kommen aus dem Browserspiel. Liegt es nicht daneben (z. B. in der CI),
# werden die eingecheckten Fassungen in assets/ benutzt.
assets/levels.json: $(wildcard $(DINO)/js/levels.js)
	node tools/dump-levels.mjs $< > $@

assets/music.json: $(wildcard $(DINO)/js/music.js)
	node tools/dump-music.mjs $< > $@

src/data.h: assets/levels.json assets/music.json tools/gen_data.py tools/art.py tools/figures.py assets/chargen_openroms.rom
	python3 tools/gen_data.py assets/levels.json assets/chargen_openroms.rom

data: src/data.h

build/dinogirl.d64 build/dinogirl.prg &: src/main.c src/data.h | build
	$(OSCAR64) $(OFLAGS) -d64=build/dinogirl.d64 -o=build/dinogirl.prg src/main.c

run: build/dinogirl.prg
	$(X64) -autostartprgmode 1 build/dinogirl.prg

clean:
	rm -rf build

.PHONY: all data run clean
