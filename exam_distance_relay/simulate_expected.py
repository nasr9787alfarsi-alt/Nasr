"""Numerical check of the Zone-1 distance relay quiz circuit (same values as the Simulink model).
Per-phase time-domain simulation (balanced Y-grounded system, 3-phase-to-ground fault)
+ one-cycle DFT phasor estimation, like the Sequence Analyzer in Simulink."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

f, w = 50.0, 2 * np.pi * 50.0
VLL = 11e3
Vph = VLL / np.sqrt(3)
Vm = Vph * np.sqrt(2)
Rs, Ls = 0.01, 1e-4                      # (almost ideal) source impedance
Rl, Ll = 10.0, 20.0 / w                  # full line 10 + j20 ohm
P, Q = 2.4e6, 1.8e6                      # R-L load 3 MVA, pf 0.8
S2 = P**2 + Q**2
Rload, Lload = VLL**2 * P / S2, VLL**2 * Q / S2 / w
x_fault = 0.5                            # fault at 50 % of the line
t_fault, t_end, dt = 0.10, 0.25, 50e-6
Zline = complex(Rl, w * Ll)
Zset = 0.8 * abs(Zline)

N = int(round(1 / (f * dt)))
t = np.arange(0, t_end, dt)
phis = [0, -2 * np.pi / 3, 2 * np.pi / 3]

# pre-fault steady state initial currents
Rpre, Lpre = Rs + Rl + Rload, Ls + Ll + Lload
Rf, Lf = Rs + x_fault * Rl, Ls + x_fault * Ll

i = np.zeros((3, len(t)))
vm = np.zeros((3, len(t)))
for k, ph in enumerate(phis):
    Zp = complex(Rpre, w * Lpre)
    i[k, 0] = (Vm / abs(Zp)) * np.sin(ph - np.angle(Zp))

trip = np.zeros(len(t)); cb_closed = np.ones((3, len(t)))
Zmag = np.full(len(t), np.nan)
tripped, t_trip = False, None
open_ph = [False] * 3
kern = np.exp(-1j * w * dt * np.arange(N))

for n in range(1, len(t)):
    tn = t[n]
    for k, ph in enumerate(phis):
        v = Vm * np.sin(w * tn + ph)
        if open_ph[k]:
            i[k, n] = 0.0; vm[k, n] = 0.0; cb_closed[k, n] = 0
            continue
        R, L = (Rf, Lf) if tn >= t_fault else (Rpre, Lpre)
        i[k, n] = (v + L / dt * i[k, n - 1]) / (R + L / dt)       # backward Euler
        di = (i[k, n] - i[k, n - 1]) / dt
        vm[k, n] = v - Rs * i[k, n] - Ls * di
        # breaker opens at first current zero after trip
        if tripped and np.sign(i[k, n]) != np.sign(i[k, n - 1]):
            open_ph[k] = True; i[k, n] = 0.0
    # relay (phase A one-cycle DFT, equals positive sequence for balanced fault)
    if n >= N:
        Vp = np.dot(vm[0, n - N + 1:n + 1], kern[::-1])
        Ip = np.dot(i[0, n - N + 1:n + 1], kern[::-1])
        if abs(Ip) * np.sqrt(2) / N > 1.0 and not open_ph[0]:
            Zmag[n] = abs(Vp / Ip)
            if not tripped and tn > 0.04 and Zmag[n] <= Zset:
                tripped, t_trip = True, tn
    trip[n] = 1.0 if tripped else 0.0
vm[:, 0] = Vm * np.sin(np.array(phis))

Zload_seen = abs(Zline + complex(Rload, w * Lload))
print(f"Vph = {Vph:.2f} V rms, |Zline| = {abs(Zline):.3f} ohm @ {np.degrees(np.angle(Zline)):.2f} deg")
print(f"Zone-1 setting = {Zset:.3f} ohm, Lline = {Ll*1e3:.3f} mH")
print(f"Load R = {Rload:.3f} ohm, L = {Lload*1e3:.3f} mH")
print(f"Normal: Z seen = {Zload_seen:.2f} ohm, I = {Vph/Zload_seen:.1f} A rms")
print(f"Fault 50%: Z seen = {x_fault*abs(Zline):.3f} ohm, I = {Vph/(x_fault*abs(Zline)):.1f} A rms")
print(f"Trip at t = {t_trip:.4f} s ({(t_trip-t_fault)*1e3:.1f} ms after fault)")
print("Zmag before fault:", np.nanmean(Zmag[(t > 0.05) & (t < 0.1)]))

fig, ax = plt.subplots(4, 1, figsize=(12, 11), sharex=True)
cols = ["#d4a017", "#1f77b4", "#d62728"]
for k, c in enumerate(cols):
    ax[0].plot(t, vm[k] / 1e3, c, lw=1.2, label="ABC"[k])
    ax[1].plot(t, i[k], c, lw=1.2, label="ABC"[k])
ax[0].set_ylabel("Vabc at relay (kV)"); ax[1].set_ylabel("Iabc (A)")
ax[2].plot(t, Zmag, "k", lw=1.5, label="|Z| measured")
ax[2].axhline(Zset, color="r", ls="--", label=f"Zone-1 setting {Zset:.2f} Ω")
ax[2].set_ylim(0, 80); ax[2].set_ylabel("|Z| (Ω)")
ax[3].plot(t, trip, "r", lw=2, label="Trip")
ax[3].plot(t, cb_closed[0], "b--", lw=1.5, label="CB phase A closed")
ax[3].set_ylim(-0.1, 1.2); ax[3].set_ylabel("Signal"); ax[3].set_xlabel("Time (s)")
for a in ax:
    a.grid(alpha=0.35); a.legend(loc="upper right", fontsize=9)
    a.axvline(t_fault, color="gray", ls=":")
ax[0].set_title("Expected waveforms – Zone-1 distance relay, 3-phase fault at 50 % of line at t = 0.1 s\n"
                "(Python numerical check of the same circuit; your Simulink Scope should look like this)", fontsize=12)
plt.tight_layout()
plt.savefig("/home/user/Nasr/exam_distance_relay/3_expected_waveform.png", dpi=150, facecolor="white")
