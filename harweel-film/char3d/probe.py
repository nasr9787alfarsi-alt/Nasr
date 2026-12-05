import sys, numpy as np
sys.path.insert(0, '.')
import importlib
def front_y(fn, x, z, y0=-0.25, y1=0.0, n=2500):
    ys = np.linspace(y0, y1, n); P = np.stack([np.full(n, x), ys, np.full(n, z)], 1)
    d = fn(P); i = np.argmax(d < 0); return ys[i] if d[i] < 0 else None
def side_x(fn, y, z, n=2500):
    xs = np.linspace(0.25, 0, n); P = np.stack([xs, np.full(n, y), np.full(n, z)], 1)
    d = fn(P); i = np.argmax(d < 0); return xs[i] if d[i] < 0 else None
