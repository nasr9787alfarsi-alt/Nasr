"""Timeline shared by picture, music, effects and voice. 24 fps, 96 bpm: one beat = 15 frames, every scene change falls on a beat."""
import numpy as np
FPS=24; BEAT=.625; LN=[90,75,75,105,150,105,120]; AT=[sum(LN[:i]) for i in range(8)]
SRC=[96,88,96,112,144,120] # length of each shot in its own frames
T0=[a/FPS for a in AT]
def shot(s,f): return (AT[s-1]+f*(LN[s-1]-1)/(SRC[s-1]-1))/FPS # frame f inside shot s -> film time in seconds
HIT=25.625 # logo and musical resolution
