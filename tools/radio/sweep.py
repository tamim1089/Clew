#!/usr/bin/env python3
"""Desk tests 0 and 0b (docs/hardware.md) for one Nuand bladeRF 2.0 micro xA4.

NEVER RUN ON A REAL RADIO. We own no board. Only the --fake path has run.

Wiring (cables only, never an antenna):
  TX1 - 30 dB - cable - divider input
  divider output 1 - cable - 30 dB - RX1   (stands for the wall signal)
  divider output 2 - cable - 30 dB - RX2   (the cable copy)
The result per tone is RX1 divided by RX2. With only one receive cable there is
nothing to divide by, so both cables are needed.

0b (default): 1.6 to 4.4 GHz, 757 tones 3.7 MHz apart, several tones per piece,
20 sweeps spread over 5 minutes. Pieces are 28 MHz wide at the default 30.72e6
samples per second; --rate 61.44e6 gives 56 MHz pieces, but two receive ports at
that rate may be more than USB carries, and lost samples are NOT detected here. --test0: seven pieces 50 MHz apart, one tone each, 100 rounds.
--test0 is NOT all of test 0: that needs two radios that line up their steps from
the received signal, and this file drives one radio.

The board leaks some of TX into its own receivers, and that leak is steady enough
to pass the phase test. So before the sweeps you unplug each receive cable in
turn, and every tone on that port has to fall by 20 dB.

Every radio call is from Nuand's Python binding:
  [B] https://github.com/Nuand/bladeRF/blob/master/host/libraries/libbladeRF_bindings/python/bladerf/_bladerf.py
      BladeRF(), Channel(), CHANNEL_RX/TX, frequency, sample_rate, bandwidth,
      gain_mode, gain, enable, sync_config, sync_tx, sync_rx, close
  [H] https://github.com/Nuand/bladeRF/blob/master/host/libraries/libbladeRF/include/libbladeRF.h
      two-channel sample order (channel 0, channel 1, ...), and that disabling
      an RX channel stops the stream
"""
import argparse
import sys
import threading
import time

import numpy as np

SPACING = 3.7e6      # tone spacing, Hz
N = 12288            # length of the repeated waveform; puts every tone on an FFT bin
SHIFT = 0.925e6      # keeps tones off 0 Hz and off each other's mirror
CAPTURE = 4 * N      # samples kept per piece, per receive port
BUFFERS, BUFSIZE, TRANSFERS = 16, 8192, 8
SENTENCE = "cables and attenuators in place"
MIN_SNR_DB = 20.0    # our rule, not from hardware.md: below this a tone counts as lost


def make_plan(test0, rate):
    """List of (centre_hz, tone offsets in Hz from the centre), and how many of
    the tones to keep. Every piece sends the same offsets, so the transmit buffer
    never changes; the last piece's extra tones are dropped."""
    if test0:
        return [(2.0e9 + 50e6 * i - SHIFT, np.array([SHIFT])) for i in range(7)], 7
    tones = 1.6e9 + SPACING * np.arange(757)
    per = int(min(56e6, 0.92 * rate) // SPACING)
    offsets = SPACING * (np.arange(per) - (per - 1) / 2) - SHIFT
    plan = [(tones[i] + SPACING * (per - 1) / 2 + SHIFT, offsets)
            for i in range(0, len(tones), per)]
    return plan, len(tones)


def waveform(offsets, rate):
    """Sum of tones with spread-out start phases, peak 1800 of 2047 counts."""
    t = np.arange(N) / rate
    k = np.arange(len(offsets))
    start = -np.pi * k * (k - 1) / len(offsets)
    x = np.exp(1j * (2 * np.pi * np.outer(t, offsets) + start)).sum(axis=1)
    return x * 1800 / np.abs(x).max()


class BladeRadio:
    """The real board. Calls: see [B] and [H] above."""

    def __init__(self, rate, tx_gain, rx_gain):
        import bladerf
        self.b = bladerf
        self.dev = bladerf.BladeRF()
        self.tx = self.dev.Channel(bladerf.CHANNEL_TX(0))
        self.rx = [self.dev.Channel(bladerf.CHANNEL_RX(i)) for i in (0, 1)]
        for ch, gain in [(self.tx, tx_gain), (self.rx[0], rx_gain), (self.rx[1], rx_gain)]:
            ch.sample_rate = int(rate)
            ch.bandwidth = int(min(56e6, 0.92 * rate))
            if not ch.is_tx:
                ch.gain_mode = bladerf.GainMode.Manual
            ch.gain = gain
        for layout in (bladerf.ChannelLayout.TX_X1, bladerf.ChannelLayout.RX_X2):
            self.dev.sync_config(layout, bladerf.Format.SC16_Q11,
                                 BUFFERS, BUFSIZE, TRANSFERS, 3500)
        for ch in [self.tx] + self.rx:
            ch.enable = True
        self.out = None
        self.stop = threading.Event()
        self.error = None
        self.thread = threading.Thread(target=self._send, daemon=True)

    def _send(self):
        try:
            while not self.stop.is_set():
                buf = self.out
                self.dev.sync_tx(buf, len(buf) // 4, timeout_ms=3500)
        except Exception as e:          # reported by the receive side
            self.error = e

    def tune(self, centre, wave):
        iq = np.empty(2 * len(wave), dtype=np.int16)
        iq[0::2], iq[1::2] = np.round(wave.real), np.round(wave.imag)
        self.out = bytearray(iq.tobytes())
        self.tx.frequency = int(round(centre))
        self.rx[0].frequency = int(round(centre))
        self.rx[1].frequency = int(round(centre))
        if not self.thread.is_alive():
            self.thread.start()
        time.sleep(0.0005)

    def _read(self, per_port):
        total = 2 * per_port                     # both ports, interleaved
        buf = bytearray(total * 4)
        self.dev.sync_rx(buf, total, timeout_ms=3500)
        return np.frombuffer(buf, dtype=np.int16)

    def capture(self):
        # Throw away what was queued before the retune: more than all buffers hold.
        self._read((BUFFERS + 4) * BUFSIZE // 2)
        self._read((BUFFERS + 4) * BUFSIZE // 2)
        raw = self._read(CAPTURE).astype(float)
        if self.error:
            raise self.error
        return raw[0::4] + 1j * raw[1::4], raw[2::4] + 1j * raw[3::4]

    def close(self):
        self.stop.set()
        if self.thread.is_alive():
            self.thread.join(timeout=5)
        for ch in [self.tx] + self.rx:
            ch.enable = False
        self.dev.close()


class FakeRadio:
    """A made-up board: two cables of known delay, noise, a random phase at every
    hop, chosen phase wobble on port 1, and optionally one hop that loses lock."""

    DELAY = (7.3e-9, 5.1e-9)                     # seconds, port 1 and port 2

    def __init__(self, rate, wobble_deg, lose, leak_db, seed=1):
        self.leak = 10 ** (leak_db / 20)         # leak next to the cable signal
        self.unplugged = None
        self.rate, self.wobble, self.lose = rate, np.radians(wobble_deg), lose
        self.rng = np.random.default_rng(seed)
        self.hop = -1
        self.pieces = None

    def tune(self, centre, wave):
        self.centre, self.wave = centre, wave
        self.hop += 1
        self.lo = np.exp(2j * np.pi * self.rng.random())   # same on both ports

    def capture(self):
        spec = np.fft.fft(self.wave)
        f = self.centre + np.fft.fftfreq(N, 1 / self.rate)
        start = int(self.rng.integers(N))
        out = []
        for port, delay in enumerate(self.DELAY):
            h = 0.5 * np.exp(-2j * np.pi * f * delay) * self.lo
            if port == 0:
                h = h * np.exp(1j * self.wobble * self.rng.standard_normal(N))
            leak = 0.5 * self.leak * np.exp(-2j * np.pi * f * 1e-9) * self.lo
            h = leak if self.unplugged == port else h + leak
            x = np.roll(np.tile(np.fft.ifft(spec * h), CAPTURE // N), start)
            if self.lose is not None and (self.hop // self.pieces - 2, self.hop % self.pieces) == self.lose:
                x = x * np.exp(2j * np.pi * 1.234e6 * np.arange(CAPTURE) / self.rate)
            noise = self.rng.standard_normal(CAPTURE) + 1j * self.rng.standard_normal(CAPTURE)
            x = x + 3 * noise
            out.append(np.round(x.real) + 1j * np.round(x.imag))
        return out[0], out[1]

    def close(self):
        pass


def measure(x, offsets, rate):
    """Complex value of each tone and its height over the noise, in dB."""
    spec = np.fft.fft(x) / len(x)
    bins = np.round(offsets * len(x) / rate).astype(int) % len(x)
    floor = np.median(np.delete(np.abs(spec), bins)) + 1e-12
    return spec[bins], 20 * np.log10(np.abs(spec[bins]) / floor + 1e-12)


def leak_check(radio, plan, keep, rate, ask):
    """Level of every tone with both cables on, then with each one off.
    Returns the smallest fall in dB seen on port 1 and on port 2."""
    def levels():
        out = [[], []]
        for centre, offsets in plan:
            radio.tune(centre, waveform(offsets, rate))
            for port, x in enumerate(radio.capture()):
                out[port].extend(np.abs(measure(x, offsets, rate)[0]))
        return np.array(out)[:, :keep] + 1e-12

    ask("Both cables on. Press Enter.")
    on = levels()
    falls = []
    for port, name in enumerate(("RX1", "RX2")):
        ask(f"Unplug the cable at {name}, leave the other one on. Press Enter.")
        radio.unplugged = port
        falls.append(float((20 * np.log10(on[port] / levels()[port])).min()))
        radio.unplugged = None
        ask(f"Plug {name} back in. Press Enter.")
    return falls


def run(radio, plan, sweeps, rate, keep, gap):
    """The same code for the real and the made-up radio."""
    freqs = np.concatenate([c + o for c, o in plan])
    ratio = np.zeros((sweeps, len(freqs)), complex)
    snr = np.zeros((sweeps, len(freqs)))
    stamp = np.zeros((sweeps, len(freqs)))
    seconds, clipped = [], False
    waves = [waveform(o, rate) for _, o in plan]
    for s in range(sweeps):
        if s:
            time.sleep(gap)
        t0, col = time.perf_counter(), 0
        for (centre, offsets), wave in zip(plan, waves):
            radio.tune(centre, wave)
            x1, x2 = radio.capture()
            top = max(np.abs(x1.real).max(), np.abs(x1.imag).max(),
                      np.abs(x2.real).max(), np.abs(x2.imag).max())
            clipped = clipped or top >= 2040
            v1, s1 = measure(x1, offsets, rate)
            v2, s2 = measure(x2, offsets, rate)
            here = slice(col, col + len(offsets))
            ratio[s, here] = v1 / v2
            snr[s, here] = np.minimum(s1, s2)
            stamp[s, here] = time.time()
            col += len(offsets)
        seconds.append(time.perf_counter() - t0)
    return freqs[:keep], ratio[:, :keep], snr[:, :keep], stamp[:, :keep], seconds, clipped


def judge(args, falls, freqs, ratio, snr, stamp, seconds, clipped):
    unit = ratio / np.abs(ratio)
    mean = unit.mean(axis=0)
    dev = np.angle(unit * np.conj(mean))
    spread = np.degrees(np.sqrt((dev ** 2).mean(axis=0)))
    lost = np.argwhere(snr < MIN_SNR_DB)
    limit = 3.0 if args.test0 else 20.0
    t = float(np.median(seconds))

    with open(args.out, "w") as f:
        f.write("sweep,unix_time,freq_hz,strength_db,phase_deg,snr_db\n")
        for s in range(len(ratio)):
            for i, hz in enumerate(freqs):
                f.write(f"{s},{stamp[s, i]:.6f},{hz:.0f},{20 * np.log10(abs(ratio[s, i])):.3f},"
                        f"{np.degrees(np.angle(ratio[s, i])):.3f},{snr[s, i]:.1f}\n")

    worst = int(np.argmax(spread))
    print(f"test {'0 (one radio only)' if args.test0 else '0b'}: {len(freqs)} tones, {len(ratio)} sweeps, saved to {args.out}")
    print(f"phase spread per tone: middle {np.median(spread):.1f} deg, worst {spread[worst]:.1f} deg "
          f"at {freqs[worst] / 1e9:.4f} GHz, tones over {limit:.0f} deg: {(spread > limit).sum()}")
    if not args.test0:
        phase = np.unwrap(np.angle(mean))
        delay = -np.polyfit(freqs, phase, 1)[0] / (2 * np.pi)
        print(f"port 1 cable path minus port 2 path: {delay * 1e9:.2f} ns")
    print(f"seconds per sweep: {t:.3f}" + (" (made-up radio, not a radio time)" if args.fake else ""))

    print(f"with a cable off, every tone fell by at least: RX1 {falls[0]:.0f} dB, RX2 {falls[1]:.0f} dB")
    print(f"the sweeps covered {stamp.max() - stamp.min():.0f} s; drift slower than that is not seen")

    why = []
    if min(falls) < 20:
        why.append("a tone fell less than 20 dB with its cable off: leak inside the radio, or wrong port")
    if spread[worst] > limit:
        why.append(f"worst phase spread over {limit:.0f} deg")
    if len(lost):
        s, i = lost[0]
        why.append(f"{len(lost)} lost tones (first: sweep {s + 1}, {freqs[i] / 1e9:.4f} GHz): lock or cable")
    if clipped:
        why.append("input clipped, lower --rx-gain")
    if args.test0 and not args.fake and t >= 0.1:
        why.append("one round took 100 ms or more")
    if args.test0 and args.fake:
        print("round time under 100 ms: not judged on a made-up radio")
    if why:
        print("FAIL: " + "; ".join(why))
    else:
        note = "" if args.test0 else (", with margin (15 deg)" if spread[worst] <= 15 else ", without margin")
        print("PASS" + note)
    return 1 if why else 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Desk tests 0 and 0b. Never run on a real radio.")
    p.add_argument("--test0", action="store_true")
    p.add_argument("--sweeps", type=int, help="default 20, or 100 with --test0")
    p.add_argument("--rate", type=float, default=30.72e6, choices=[30.72e6, 61.44e6],
                   help="samples per second")
    p.add_argument("--minutes", type=float, help="spread the sweeps over this long; default 5, 0 with --fake")
    p.add_argument("--tx-gain", type=int, default=50)
    p.add_argument("--rx-gain", type=int, default=30)
    p.add_argument("--out", default="sweep.csv")
    p.add_argument("--fake", action="store_true", help="made-up radio, sends nothing")
    p.add_argument("--fake-wobble", type=float, default=1.0, help="phase wobble, deg rms")
    p.add_argument("--fake-lose", help="SWEEP,PIECE that loses lock, counted from 0")
    p.add_argument("--fake-leak", type=float, default=-50.0, help="leak next to the cable signal, dB")
    args = p.parse_args(argv)
    sweeps = args.sweeps or (100 if args.test0 else 20)
    if sweeps < 2:
        p.error("need at least 2 sweeps to measure a spread")
    plan, keep = make_plan(args.test0, args.rate)
    minutes = args.minutes if args.minutes is not None else (0 if args.fake else 5)

    if args.fake:
        lose = tuple(int(v) for v in args.fake_lose.split(",")) if args.fake_lose else None
        radio = FakeRadio(args.rate, args.fake_wobble, lose, args.fake_leak)
        radio.pieces = len(plan)
    else:
        print("This radio will transmit. Cables only, no antenna. TX1 - 30 dB - cable - divider;")
        print("each divider output - cable - 30 dB - RX1 and RX2.")
        if not sys.stdin.isatty() or input(f'Type "{SENTENCE}" to send: ').strip() != SENTENCE:
            sys.exit("Not confirmed. Nothing was sent.")
        radio = BladeRadio(args.rate, args.tx_gain, args.rx_gain)
    try:
        ask = (lambda text: None) if args.fake else input
        falls = leak_check(radio, plan, keep, args.rate, ask)
        data = run(radio, plan, sweeps, args.rate, keep, minutes * 60 / sweeps)
    finally:
        radio.close()
    return judge(args, falls, *data)


if __name__ == "__main__":
    sys.exit(main())
