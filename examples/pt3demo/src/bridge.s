	.assume ADL=1
	.section .rodata
	.global _engine_image, _engine_end
_engine_image:
	.incbin "engine.bin"
_engine_end:
	.global _amp_begin, _amp_tick, _amp_end, _timer_start, _timer_ticks, _timer_stop
	.equ _amp_begin,   0x0a0000
	.equ _amp_tick,    0x0a0004
	.equ _amp_end,     0x0a0008
	.equ _timer_start, 0x0a000c
	.equ _timer_ticks, 0x0a0010
	.equ _timer_stop,  0x0a0014
