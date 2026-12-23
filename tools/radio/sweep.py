#!/usr/bin/env python3
"""Desk tests 0, 0b and 1 (docs/hardware.md) for Nuand bladeRF 2.0 micro xA4.

NEVER RUN ON A REAL RADIO. We own no board. Only the --fake path has run.

FIRST screw a 30 dB attenuator onto every radio port you use, and leave it there.
Then no cable mistake can overdrive a receiver (sums below). Cables only, never an
antenna.

  (nothing)      test 0b, one radio: 1.6 to 4.4 GHz, 757 tones, 20 sweeps over 5
                 minutes. TX1 - cable - divider; divider - cable - RX1; divider -
                 cable - RX2. You then unplug each receive cable: every tone on
                 that port must fall 20 dB, or the board is hearing its own leak.
  --permit-bands test 0b without the mobile and aircraft bands, 1.6 to 4.2 GHz:
                 no tone and no centre frequency inside them. What leaks out while
                 the radio retunes, or beside each tone, is NOT measured.
  --test0        test 0, two radios, same three cables: radio A sends (TX1),
                 radio B listens (RX1, RX2) on its own clock. B is told nothing:
                 it steps when it hears A arrive on the next frequency. It divides
                 RX1 by RX2, which removes both clocks. Pass: phase of each tone
                 steady to 10 degrees rms, one round of seven under 100 ms.
  --planted 72   test 1 (or 90): TX1 - cable - divider 1; divider 1 - cable - RX2
                 and - cable - divider 2; TX2 (three attenuators) - cable -
                 divider 2; divider 2 - cable - RX1. The TX2 line is 72 or 90 dB
                 under the main one and one 1 m cable shorter, so it must be found
                 at -1.4 m from the main line, and not found once it is unplugged.
                 This version marks the line with a 7.6 Hz offset and finds its
                 distance over 2.00 to 2.63 GHz. hardware.md asks for 0.3 Hz at
                 four frequencies, which is harder; that is NOT tested here.

Highest level at a receiver input (calculated, cable loss ignored), with the
radio's largest output of +8 dBm (Nuand product brief, seen as a search summary):
  wired as above          +8 - 30 - 6 (divider) - 30 = -58 dBm
  any cable, port to port +8 - 30 - 30               = -52 dBm
  one attenuator left off +8 - 30                    = -22 dBm
Limit of the receiver chip: +2.5 dBm peak, AD9361 data sheet, absolute maximum
(seen as a search summary; Nuand's own input limit: not found)
https://www.analog.com/media/en/technical-documentation/data-sheets/ad9361.pdf
Only a bare cable from a TX port to an RX port (+8 dBm) breaks it.

Every radio call is from Nuand's Python binding:
  [B] https://github.com/Nuand/bladeRF/blob/master/host/libraries/libbladeRF_bindings/python/bladerf/_bladerf.py
      BladeRF(devinfo=...), get_device_list, Channel(), CHANNEL_RX/TX, frequency, sample_rate, bandwidth,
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
C = 299792458.0
CABLE_VF = 0.695     # speed in RG-316 cable as a share of light (assumed, not from the shop page)
MIN_SNR_DB = 20.0    # our rule, not from hardware.md: below this a tone counts as lost


def make_plan(rate):
    """List of (centre_hz, tone offsets in Hz from the centre), and how many of
    the tones to keep. Every piece sends the same offsets, so the transmit buffer
    never changes; the last piece's extra tones are dropped."""
    tones = 1.6e9 + SPACING * np.arange(757)
    per = int(min(56e6, 0.92 * rate) // SPACING)
    offsets = SPACING * (np.arange(per) - (per - 1) / 2) - SHIFT
    plan = [(tones[i] + SPACING * (per - 1) / 2 + SHIFT, offsets)
            for i in range(0, len(tones), per)]
    return plan, len(tones)


# MHz left to send in once 1710-1785, 1805-1880, 1920-2200, 2300-2400, 2496-2900
# and 3300-3800 are taken out of 1.6 to 4.2 GHz (debate/agents/lynx/holes.md).
ALLOWED = [(1600, 1710), (1785, 1805), (1880, 1920), (2200, 2300), (2400, 2496),
           (2900, 3300), (3800, 4200)]


def make_permit_plan(rate):
    """Like make_plan, but four tones a piece, each piece wholly inside one
    allowed band. Also returns which tones to keep (pieces overlap at band ends)."""
    offsets = SPACING * (np.arange(4) - 1.5) - SHIFT
    grid = 1.6e9 + SPACING * np.arange(757)
    plan = []
    for lo, hi in ALLOWED:
        low = lo * 1e6 + (0 if lo == 1600 else 1e6)          # 1 MHz off each edge
        inside = grid[(grid >= low) & (grid + 2 * SHIFT <= hi * 1e6 - 1e6)]
        starts = list(range(0, len(inside) - 3, 4))
        if len(inside) % 4:
            starts.append(len(inside) - 4)
        plan += [(inside[i] + SPACING * 1.5 + SHIFT, offsets) for i in starts]
    freqs = np.concatenate([c + o for c, o in plan])
    return plan, np.sort(np.unique(np.round(freqs), return_index=True)[1])


def waveform(offsets, rate):
    """Sum of tones with spread-out start phases, peak 1800 of 2047 counts."""
    t = np.arange(N) / rate
    k = np.arange(len(offsets))
    start = -np.pi * k * (k - 1) / len(offsets)
    x = np.exp(1j * (2 * np.pi * np.outer(t, offsets) + start)).sum(axis=1)
    return x * 1800 / np.abs(x).max()


def to_iq(*channels):
    """Complex counts, one array per channel, to the board's interleaved bytes."""
    n = len(channels)
    iq = np.empty(2 * n * len(channels[0]), dtype=np.int16)
    for k, wave in enumerate(channels):
        iq[2 * k::2 * n], iq[2 * k + 1::2 * n] = np.round(wave.real), np.round(wave.imag)
    return bytearray(iq.tobytes())


class BladeRadio:
    """The real board. Calls: see [B] and [H] above."""

    def __init__(self, rate, tx_gain, rx_gain, devinfo=None, send=1, receive=True,
                 bufsize=BUFSIZE):
        import bladerf
        self.b, self.bufsize = bladerf, bufsize
        self.dev = bladerf.BladeRF(devinfo=devinfo)
        self.txs = [self.dev.Channel(bladerf.CHANNEL_TX(i)) for i in range(send)]
        self.rx = [self.dev.Channel(bladerf.CHANNEL_RX(i)) for i in (0, 1)] if receive else []
        self.tx = self.txs[0] if send else None
        for ch in self.txs + self.rx:
            ch.sample_rate = int(rate)
            ch.bandwidth = int(min(56e6, 0.92 * rate))
            if not ch.is_tx:
                ch.gain_mode = bladerf.GainMode.Manual
            ch.gain = tx_gain if ch.is_tx else rx_gain
        layouts = []
        if send:
            layouts.append(bladerf.ChannelLayout.TX_X2 if send == 2 else bladerf.ChannelLayout.TX_X1)
        if receive:
            layouts.append(bladerf.ChannelLayout.RX_X2)
        for layout in layouts:
            self.dev.sync_config(layout, bladerf.Format.SC16_Q11,
                                 BUFFERS, bufsize, TRANSFERS, 3500)
        for ch in self.txs + self.rx:
            ch.enable = True
        self.out = None
        self.stop = threading.Event()
        self.error = None
        self.thread = threading.Thread(target=self._send, daemon=True)

    def set_send(self, centre, buf):
        self.out = buf
        for ch in self.txs[:1]:          # both TX channels share one oscillator
            ch.frequency = int(round(centre))
        if not self.thread.is_alive():
            self.thread.start()

    def set_listen(self, centre):
        for ch in self.rx:
            ch.frequency = int(round(centre))

    def now(self):
        return time.perf_counter()

    def _send(self):
        try:
            while not self.stop.is_set():
                buf = self.out
                self.dev.sync_tx(buf, len(buf) // 4, timeout_ms=3500)
        except Exception as e:          # reported by the receive side
            self.error = e

    def tune(self, centre, wave):
        self.set_send(centre, to_iq(wave))
        self.set_listen(centre)
        time.sleep(0.0005)

    def _read(self, per_port):
        total = 2 * per_port                     # both ports, interleaved
        buf = bytearray(total * 4)
        self.dev.sync_rx(buf, total, timeout_ms=3500)
        return np.frombuffer(buf, dtype=np.int16)

    def flush(self):
        # Throw away what was queued before the retune: more than all buffers hold.
        for _ in range(2):
            self._read((BUFFERS + 4) * self.bufsize // 2)

    def take(self, per_port):
        raw = self._read(per_port).astype(float)
        if self.error:
            raise self.error
        return raw[0::4] + 1j * raw[1::4], raw[2::4] + 1j * raw[3::4]

    def capture(self):
        self.flush()
        return self.take(CAPTURE)

    def close(self):
        self.stop.set()
        if self.thread.is_alive():
            self.thread.join(timeout=5)
        for ch in self.txs + self.rx:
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
            if self.lose is not None and (self.hop // self.pieces - 3, self.hop % self.pieces) == self.lose:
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
        return np.array(out)[:, keep] + 1e-12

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
    return freqs[keep], ratio[:, keep], snr[:, keep], stamp[:, keep], seconds, clipped


PIECES = [2.0e9 + 50e6 * i for i in range(7)]      # test 0, seven pieces
MARK = [1e6 * (i + 1) for i in range(7)]          # each piece's own tone, Hz
LISTEN = 8192                                     # samples per look


class Pair:
    """Two real boards. A thread steps the sender on A's side; the listener side
    is given nothing but its own received samples."""

    def __init__(self, args, rate=30.72e6):
        import bladerf
        found = bladerf.get_device_list()
        if len(found) != 2:
            sys.exit(f"Test 0 needs two radios plugged in; found {len(found)}.")
        t = np.arange(BUFSIZE) / rate
        waves = [to_iq(1600 * np.exp(2j * np.pi * round(f * BUFSIZE / rate) * rate / BUFSIZE * t))
                 for f in MARK]
        for a, b in ((0, 1), (1, 0)):      # find which radio the cables make the sender
            self.tx = BladeRadio(rate, args.tx_gain, args.rx_gain, found[a], 1, False, 2048)
            self.rx = BladeRadio(rate, args.tx_gain, args.rx_gain, found[b], 0, True, 2048)
            self.tx.set_send(PIECES[0], waves[0])
            self.rx.set_listen(PIECES[0])
            time.sleep(0.2)                # let the sender's stream start
            self.rx.flush()
            x2 = self.rx.take(LISTEN)[1]
            if clean_tone(x2, MARK[0], rate):
                break
            self.close()
        else:
            sys.exit("Neither radio hears the other on RX2. Check the three cables.")
        self.go = threading.Event()
        self.thread = threading.Thread(target=self._step, args=(waves, args.dwell), daemon=True)
        self.thread.start()

    def _step(self, waves, dwell):
        i = 0
        while not self.go.is_set():
            self.tx.set_send(PIECES[i % 7], waves[i % 7])
            time.sleep(dwell)
            i += 1

    def listen(self, i):
        self.rx.set_listen(PIECES[i])
        self.rx.flush()

    def look(self):
        return self.rx.take(LISTEN)

    def now(self):
        return time.perf_counter()

    def close(self):
        if hasattr(self, "go"):
            self.go.set()
            self.thread.join(timeout=5)
        self.tx.close()
        self.rx.close()


class FakePair:
    """Made-up pair with its own clock: the sender walks the seven pieces on a
    schedule the listener never sees; a clock error that may drift; a random
    phase at every hop of either radio; noise; chosen wobble on RX1."""

    def __init__(self, args, rate=30.72e6):
        self.rate, self.dwell, self.drift = rate, args.dwell, args.fake_drift
        self.wobble = np.radians(args.fake_wobble)
        self.rng = np.random.default_rng(1)
        self.t, self.piece, self.phase = 0.0037, 0, {}

    def listen(self, i):
        self.piece = i
        self.t += 0.0006
        self.lo = np.exp(2j * np.pi * self.rng.random())

    def look(self):
        n = LISTEN
        start, self.t = self.t, self.t + n / self.rate
        t = start + np.arange(n) / self.rate
        hop = (t // self.dwell).astype(int)
        heard = hop % 7 == self.piece
        x1 = (self.rng.standard_normal(n) + 1j * self.rng.standard_normal(n)) * 3
        x2 = (self.rng.standard_normal(n) + 1j * self.rng.standard_normal(n)) * 3
        if heard.any():
            f_rf = PIECES[self.piece]
            off = (1.0 + self.drift * start) * 1e-6 * f_rf       # clock error, Hz
            k = int(hop[heard][0])
            sender = self.phase.setdefault(k, np.exp(2j * np.pi * self.rng.random()))
            tone = 500 * np.exp(2j * np.pi * (MARK[self.piece] + off) * t) * sender * self.lo
            tone[~heard] = 0
            jitter = np.exp(1j * self.wobble * self.rng.standard_normal())
            x1 += tone * jitter * np.exp(-2j * np.pi * f_rf * 9.6e-9)
            x2 += tone * np.exp(-2j * np.pi * f_rf * 4.8e-9)
        return np.round(x1), np.round(x2)

    def now(self):
        return self.t

    def close(self):
        pass


def clean_tone(x, expect, rate):
    """True if x is one steady tone near `expect` Hz from start to end."""
    for half in np.split(x, 2):
        f = np.angle(np.vdot(half[:-1], half[1:])) * rate / (2 * np.pi)
        if abs(f - expect) > 100e3:
            return False
        ref = np.exp(-2j * np.pi * f * np.arange(len(half)) / rate)
        power = np.vdot(half, half).real
        if power < len(half) * 400 or abs(np.dot(half, ref)) ** 2 < 0.8 * len(half) * power:
            return False
    return True


def follow(pair, rounds, rate=30.72e6):
    """The listener: wait on a piece until the sender shows up there, measure,
    move to the next. Uses nothing but what it receives."""
    ratio = np.zeros((rounds, 7), complex)
    raw = np.zeros((rounds, 7), complex)
    starts, lost = [], 0
    n = np.arange(LISTEN)
    for r in range(rounds):
        for i in range(7):
            pair.listen(i)
            since = pair.now()
            while True:
                x1, x2 = pair.look()
                if clean_tone(x2, MARK[i], rate):
                    ratio[r, i] = np.mean(x1 / x2)
                    raw[r, i] = np.dot(x1, np.exp(-2j * np.pi * MARK[i] * n / rate))
                    break
                if pair.now() - since > 1.0:
                    lost += 1
                    break
            if i == 0:
                starts.append(pair.now())
            if lost >= 3:
                return ratio[:r], raw[:r], np.diff(starts), lost
    return ratio, raw, np.diff(starts), lost


def spread_deg(z):
    unit = z / np.abs(z)
    dev = np.angle(unit * np.conj(unit.mean(axis=0)))
    return np.degrees(np.sqrt((dev ** 2).mean(axis=0)))


def judge_follow(args, ratio, raw, rounds_s, lost):
    why = []
    if lost:
        why.append(f"{lost} pieces never heard: cable, clocks too far apart, or the sender stopped")
    if len(ratio) >= 2 and not lost:
        spread, plain = spread_deg(ratio), spread_deg(raw)
        t = float(np.median(rounds_s))
        print(f"test 0: {len(ratio)} rounds of 7 pieces, listener on its own clock")
        print(f"phase spread without the reference: {np.median(plain):.0f} deg (two free clocks)")
        print(f"after dividing by the reference: worst {spread.max():.1f} deg (limit 10)")
        print(f"one round: {t * 1000:.0f} ms (limit 100)" + (" on the made-up clock" if args.fake else ""))
        if spread.max() > 10:
            why.append("phase spread over 10 deg")
        if t >= 0.1:
            why.append("a round took 100 ms or more")
    print("FAIL: " + "; ".join(why) if why else "PASS")
    return 1 if why else 0


# ---- test 1: the planted line
P_RATE = 2e6
P_N = 262144                       # one period of the offset
OFFSET = P_RATE / P_N              # 7.6 Hz: how the planted line is marked
BASE = 26214 * OFFSET              # about 200 kHz from the centre
P_TONES = 2.0e9 + 10e6 * np.arange(64)
EXPECT_M = -1 / CABLE_VF           # one 1 m cable shorter than the main line


def planted_waves(down_db):
    """TX1: main tone with a weak copy at +offset (tells the listener where the
    offset's cycle stands). TX2: the planted line, at +offset, turned down. The
    wiring already puts it 54 dB under the main line."""
    t = np.arange(P_N) / P_RATE
    main = 1600 * np.exp(2j * np.pi * BASE * t)
    step = np.exp(2j * np.pi * OFFSET * t)
    return main * (1 + 0.1 * step), main * step * 10 ** (-(down_db - 54) / 20)


class PlantedRadios:
    def __init__(self, args):
        import bladerf
        found = bladerf.get_device_list()
        if len(found) != 2:
            sys.exit(f"Test 1 needs two radios plugged in; found {len(found)}.")
        buf = to_iq(*planted_waves(args.planted))
        for a, b in ((0, 1), (1, 0)):
            self.tx = BladeRadio(P_RATE, args.tx_gain, args.rx_gain, found[a], 2, False)
            self.rx = BladeRadio(P_RATE, args.tx_gain, args.rx_gain, found[b], 0, True)
            self.buf = buf
            self.tune(P_TONES[0])
            time.sleep(0.2)
            self.rx.flush()
            if clean_tone(self.rx.take(LISTEN)[1], BASE, P_RATE):
                break
            self.close()
        else:
            sys.exit("Neither radio hears the other on RX2. Check the cables.")

    def tune(self, hz):
        self.tx.set_send(hz - BASE, self.buf)
        self.rx.set_listen(hz - BASE)
        time.sleep(0.01)
        self.rx.flush()

    def take(self, periods):
        return self.rx.take(periods * P_N)

    def close(self):
        self.tx.close()
        self.rx.close()


class FakePlanted:
    """Cables as delays, both radios' clocks 3 kHz apart, random phase and start
    time at every tone, noise. --fake-extra adds cable to the planted path;
    --fake-unplugged leaves the line out; --fake-crosstalk keeps it in after you
    "unplug" it."""

    def __init__(self, args):
        self.args = args
        self.rng = np.random.default_rng(1)
        self.unplugged = bool(args.fake_unplugged)
        self.main, self.line = planted_waves(args.planted)

    def tune(self, hz):
        self.f = hz

    def take(self, periods):
        n = periods * P_N
        t = np.arange(n) / P_RATE
        start = int(self.rng.integers(P_N))
        main = np.roll(np.tile(self.main, periods), start)
        line = np.roll(np.tile(self.line, periods), start)
        turn = np.exp(2j * np.pi * (3000 * t + self.rng.random()))
        per_m = 1 / (CABLE_VF * C)
        h1 = 0.3 * np.exp(-2j * np.pi * self.f * 3 * per_m)          # main, 3 cables
        h2 = 0.6 * np.exp(-2j * np.pi * self.f * 2 * per_m)          # reference
        length = 2 + self.args.fake_extra
        hp = 0.3 * 10 ** (-54 / 20) * np.exp(-2j * np.pi * self.f * length * per_m)
        x1 = h1 * main
        if not self.unplugged or self.args.fake_crosstalk:
            x1 = x1 + hp * line * 10 ** (0 if not self.unplugged else -6 / 20)
        x2 = h2 * main
        # one period here stands for the four a real run takes, so half the noise
        noise = lambda: 2.85 * (self.rng.standard_normal(n) + 1j * self.rng.standard_normal(n))
        return np.round((x1 * turn) + noise()), np.round((x2 * turn) + noise())

    def close(self):
        pass


def one_line(x1, x2):
    """Main line, planted line and two empty offsets, as ratios to the reference."""
    n = len(x1)
    step = np.exp(-2j * np.pi * OFFSET * np.arange(n) / P_RATE)
    r = x1 / x2
    power = np.abs(x2) ** 2
    mark = np.dot(power, step)
    mark = mark / abs(mark)                     # where the offset's cycle stands
    main = r.mean()
    line = np.dot(r, step) / n * np.conj(mark)
    empty = [np.dot(r, step ** k) / n for k in (-2, -3)]
    return line / main, [e / main for e in empty]


def profile(values):
    """Level in dB against distance from the main line, -15 to 15 m."""
    d = np.arange(-15, 15, 0.02)
    w = np.hanning(len(values) + 2)[1:-1]
    turn = np.exp(2j * np.pi * np.outer(d, P_TONES) / C)
    return d, 20 * np.log10(np.abs(turn @ (w * values)) / w.sum() + 1e-15)


def look_for_line(radio, periods):
    line, empty = [], []
    for hz in P_TONES:
        radio.tune(hz)
        x1, x2 = radio.take(periods)
        if np.abs(x2).max() >= 2040 or np.abs(x1).max() >= 2040:
            sys.exit("FAIL: input clipped, lower --rx-gain")
        a, e = one_line(x1, x2)
        line.append(a)
        empty.append(e)
    d, level = profile(np.array(line))
    floor = np.median(np.concatenate([profile(np.array(empty)[:, k])[1] for k in (0, 1)]))
    top = int(np.argmax(level))
    return d[top], level[top], floor


def run_planted(args, radio):
    periods = 1 if args.fake else 4
    ask = (lambda text: None) if args.fake else input
    ask("Line plugged in. Press Enter.")
    m, level, floor = look_for_line(radio, periods)
    found = level - floor >= 15
    ask("Unscrew the TX2 cable where it enters divider 2. Press Enter.")
    radio.unplugged = True
    m0, level0, floor0 = look_for_line(radio, periods)
    ghost = level0 - floor0 >= 15
    print(f"test 1, line asked at {args.planted} dB down, expected at {EXPECT_M:.1f} m from the main line")
    print(f"plugged:   strongest at {m:.2f} m, {-level:.0f} dB down, {level - floor:.0f} dB over the noise (15 needed)")
    print(f"unplugged: strongest at {m0:.2f} m, {-level0:.0f} dB down, {level0 - floor0:.0f} dB over the noise (under 15 needed)")
    why = []
    if not found:
        why.append("line not found")
    elif abs(m - EXPECT_M) > 0.5:
        why.append("line at the wrong metre")
    elif abs(-level - args.planted) > 10:
        why.append("line at the wrong strength")
    if ghost:
        why.append("something still found with the line unplugged: leak inside the sender")
    print("FAIL: " + "; ".join(why) if why else "PASS")
    return 1 if why else 0


def judge(args, falls, freqs, ratio, snr, stamp, seconds, clipped):
    unit = ratio / np.abs(ratio)
    mean = unit.mean(axis=0)
    dev = np.angle(unit * np.conj(mean))
    spread = np.degrees(np.sqrt((dev ** 2).mean(axis=0)))
    lost = np.argwhere(snr < MIN_SNR_DB)
    limit = 10.0
    t = float(np.median(seconds))

    with open(args.out, "w") as f:
        f.write("sweep,unix_time,freq_hz,strength_db,phase_deg,snr_db\n")
        for s in range(len(ratio)):
            for i, hz in enumerate(freqs):
                f.write(f"{s},{stamp[s, i]:.6f},{hz:.0f},{20 * np.log10(abs(ratio[s, i])):.3f},"
                        f"{np.degrees(np.angle(ratio[s, i])):.3f},{snr[s, i]:.1f}\n")

    worst = int(np.argmax(spread))
    print(f"test 0b: {len(freqs)} tones, {len(ratio)} sweeps, saved to {args.out}")
    print(f"phase spread per tone: middle {np.median(spread):.1f} deg, worst {spread[worst]:.1f} deg "
          f"at {freqs[worst] / 1e9:.4f} GHz, tones over {limit:.0f} deg: {(spread > limit).sum()}")
    if not args.permit_bands:                  # the gaps are too wide to count turns across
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
    if why:
        print("FAIL: " + "; ".join(why))
    else:
        print("PASS")
    return 1 if why else 0


WIRING = {
    "0b": "TX1 - cable - divider; divider - cable - RX1; divider - cable - RX2.",
    "0": "A's TX1 - cable - divider; divider - cable - B's RX1; divider - cable - B's RX2.",
    "1": "A's TX1 - cable - divider 1; divider 1 - cable - B's RX2; divider 1 - cable - divider 2;\n"
         "A's TX2 (three attenuators) - cable - divider 2; divider 2 - cable - B's RX1.",
}


def main(argv=None):
    p = argparse.ArgumentParser(description="Desk tests 0, 0b and 1. Never run on a real radio.")
    p.add_argument("--test0", action="store_true", help="two radios, listener follows the sender")
    p.add_argument("--planted", type=int, choices=[72, 90], help="test 1, line this many dB down")
    p.add_argument("--permit-bands", action="store_true",
                   help="test 0b: 1.6 to 4.2 GHz without the mobile and aircraft bands")
    p.add_argument("--sweeps", type=int, help="default 20, or 100 rounds with --test0")
    p.add_argument("--dwell", type=float, default=0.01, help="test 0: seconds the sender stays on a piece")
    p.add_argument("--rate", type=float, default=30.72e6, choices=[30.72e6, 61.44e6],
                   help="test 0b samples per second")
    p.add_argument("--minutes", type=float, help="test 0b: spread the sweeps; default 5, 0 with --fake")
    p.add_argument("--tx-gain", type=int, help="default 50, or 60 with --planted")
    p.add_argument("--rx-gain", type=int, help="default 30, or 40 with --planted")
    p.add_argument("--out", default="sweep.csv")
    p.add_argument("--fake", action="store_true", help="made-up radio, sends nothing")
    p.add_argument("--fake-wobble", type=float, default=1.0, help="phase wobble, deg rms")
    p.add_argument("--fake-lose", help="0b: SWEEP,PIECE that loses lock, counted from 0")
    p.add_argument("--fake-leak", type=float, default=-50.0, help="0b: leak next to the cable signal, dB")
    p.add_argument("--fake-drift", type=float, default=0.02, help="test 0: clock drift, ppm per second")
    p.add_argument("--fake-extra", type=float, default=0.0, help="test 1: extra metres of cable")
    p.add_argument("--fake-unplugged", action="store_true", help="test 1: line never plugged")
    p.add_argument("--fake-crosstalk", action="store_true", help="test 1: line stays when unplugged")
    args = p.parse_args(argv)
    args.tx_gain = args.tx_gain if args.tx_gain is not None else (60 if args.planted else 50)
    args.rx_gain = args.rx_gain if args.rx_gain is not None else (40 if args.planted else 30)
    test = "0" if args.test0 else "1" if args.planted else "0b"

    if not args.fake:
        print("This will transmit. Cables only, no antenna.")
        print("A 30 dB attenuator on EVERY radio port used, before any cable.")
        print(WIRING[test])
        if not sys.stdin.isatty() or input(f'Type "{SENTENCE}" to send: ').strip() != SENTENCE:
            sys.exit("Not confirmed. Nothing was sent.")

    if test == "0":
        pair = FakePair(args) if args.fake else Pair(args)
        try:
            data = follow(pair, args.sweeps or 100)
        finally:
            pair.close()
        return judge_follow(args, *data)
    if test == "1":
        radio = FakePlanted(args) if args.fake else PlantedRadios(args)
        try:
            return run_planted(args, radio)
        finally:
            radio.close()

    sweeps = args.sweeps or 20
    if sweeps < 2:
        p.error("need at least 2 sweeps to measure a spread")
    if args.permit_bands:
        plan, keep = make_permit_plan(args.rate)
    else:
        plan, keep = make_plan(args.rate)
        keep = slice(keep)
    minutes = args.minutes if args.minutes is not None else (0 if args.fake else 5)
    if args.fake:
        lose = tuple(int(v) for v in args.fake_lose.split(",")) if args.fake_lose else None
        radio = FakeRadio(args.rate, args.fake_wobble, lose, args.fake_leak)
        radio.pieces = len(plan)
    else:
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
