"""Detector with all places added up before the decision, on any path files. Simulated. The limit is not applied here: every mark is kept with its total evidence (log units), so the limit can be set afterwards on the empty houses only.
Usage: VILLA=G501 FLOOR=0 T=120 PLACES=32 CASE=empty|cat|people DRAWS=75 START=0 P4ROOT=/content/p4s3 OUT3=file.jsonl python people_v4_sum.py
empty = receiver noise only, only the highest total is kept (top); cat = one cat and nobody; people = 3 people and a cat. A shoe lies in the cat and people cases, but a still shoe before a still radar gives no movement."""
import os, json, time
os.environ.setdefault("MOVE", "measured")
import people_v4_run as R4
import numpy as np, torch
Q, V3, PA, E_ = R4.Q, R4.V3, R4.PA, os.environ.get; LOW = float(E_("LOW", 6))
if torch.cuda.is_available(): torch.cuda.set_per_process_memory_fraction(float(E_("CAP", 2.3e9)) / torch.cuda.get_device_properties(0).total_memory)
def main():
    t0 = time.time(); fl, case, n = int(E_("FLOOR", 0)), os.environ["CASE"], int(E_("PLACES", 32)); H = (R4.SimM if R4.MOVE == "measured" else R4.Sim)(PA.NAME, fl, n); np_, nc = dict(empty=(0, 0), cat=(0, 1), people=(3, 1))[case]; a = int(E_("START", 0)); base = dict(status="simulated, before the edge repair, corners of edges missing", switches=H.f.sw, villa=PA.NAME, floor=fl, places=n, T=Q.T, case=case, body=R4.BODY, move=R4.MOVE, lowcut=R4.LOWCUT, boost=R4.BOOST); print(f"# {PA.NAME} {fl} {case} T {Q.T:.0f} K {H.K} set-up {time.time() - t0:.0f} s", flush=True)
    with open(os.environ["OUT3"], "a") as fh:
        for k in range(a, a + int(E_("DRAWS", 20))):
            torch.manual_seed([501, 502].index(int(PA.NAME[1:])) * 10 ** 7 + fl * 10 ** 6 + int(Q.T) * 1000 + k + dict(empty=0, cat=10 ** 5, people=2 * 10 ** 5)[case]) if PA.NAME in ("G501", "G502") else torch.manual_seed(int(PA.NAME[1:]) * 10 ** 7 + fl * 10 ** 6 + int(Q.T) * 1000 + k)
            if case == "empty": J = None; r = dict(base, draw=k, top=round(float(H.total([H.one(H.image(H.noise(H.K), i), i) for i in range(V3.NS)]).max()), 3))
            else: real, D, C, own = H.draw4(k, np_, nc); found, info = H.find(D, C, LOW, nmax=16); r = dict(base, draw=k, low=LOW, people=H.P[real[:np_]].round(2).tolist(), cat=H.P[real[3]].round(2).tolist(), shoe=H.P[real[4]].round(2).tolist(), post=[b.get("post", "") for b in H.bod[:np_]], db=[round(b["db"], 1) for b in H.bod], own=own, found=found, info=info)
            fh.write(json.dumps(r) + "\n"); fh.flush()
            if k == a + 2: print(f"  three draws {time.time() - t0:.0f} s, memory {torch.cuda.max_memory_reserved() / 2 ** 20 if torch.cuda.is_available() else 0:.0f} MiB", flush=True)
    print(f"# done {PA.NAME} {fl} {case} T {Q.T:.0f}: {time.time() - t0:.0f} s, most memory {torch.cuda.max_memory_reserved() / 2 ** 20 if torch.cuda.is_available() else 0:.0f} MiB", flush=True)
if __name__ == "__main__": main()
