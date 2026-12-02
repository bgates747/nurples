NAME = pt3demo
RAM_SIZE = 0x60000
LDHAS_ARG_PROCESSING = 1
EZ80ASM ?= ez80asm
AMP ?= $(if $(wildcard lib/pt3play.asm),lib,../../src/asm/audio/agonAMP)
include $(shell agondev-config --makefile)

engine.bin: engine.asm $(addprefix $(AMP)/,libsupport.asm pt3play.asm pt3tab.inc ayvdp.asm)
	mkdir -p obj
	cp $^ obj/
	cd obj && $(EZ80ASM) engine.asm ../engine.bin

obj/bridge.o: engine.bin
