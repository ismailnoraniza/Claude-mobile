# Voiceover + soft music + sound effects. usage: ./py audio/audio.py build/audio.wav
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audiolib import *

B = beats(); D = B['duration']
mx = Mix(D)
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(os.path.dirname(__file__), 'voice.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
mx.sfx(0, np.frombuffer(raw, np.float32).astype(float), 1.0)

bar = 60 / 90 * 4
seq = [(65, 'add9'), (70, 'M7'), (62, 'm7'), (60, 'sus4')]
prog = [(i * bar, bar, *seq[i % 4]) for i in range(int(D / bar))]
mx.pads(prog, 0.07, cut=1200)
mx.arp(prog[1:], bar / 8, 0.035, marimba, 65, 84, (0, 2, 1, 3, 2, 4, 3, 1))

mx.sfx(8.75, click(0.6)); mx.sfx(8.8, clunk(0.25))
for t in (11.4, 12.4, 13.3, 14.3): mx.sfx(t, pop(0.22))
mx.sfx(16.0, thud(0.25))
for i in range(6): mx.sfx(19.3 + i * 0.35, click(0.18))
mx.sfx(31.4, powerup(2.5, 0.12))
for t in (38.3, 42.4, 44.75, 49.3, 54.25, 57.45, 60.6, 65.25, 70.85): mx.sfx(t, whoosh(0.45, True, 0.12))
mx.sfx(50.0, shimmer(1.4, 0.12)); mx.sfx(55.2, whoosh(1.2, False, 0.15)); mx.sfx(58.0, shimmer(1.4, 0.12))
for i in range(14): mx.sfx(71.6 + i * 0.4, click(0.14))
mx.sfx(77.3, bell(mf(77), 2.2), 0.25)
mx.write(sys.argv[1] if len(sys.argv) > 1 else 'build/audio.wav', fade_out=0.9)
