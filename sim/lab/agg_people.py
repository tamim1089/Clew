"""Tables from people_around.py score lines and people_house.py lines. Usage: python agg_people.py <score file> [house file]"""
import sys, json, numpy as np
R = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]; n = np.array([r["spots"] for r in R]); print(len(R), "villas,", n.sum(), "standing places (simulated); change between looks, middle and 95 percent:", np.round(np.mean([r["look_change"][:2] for r in R], 0), 2) if R else "")
for k, t in (("street_person", "person, 3 street stops"), ("all_person", "person, 10 stops on 4 sides"), ("street_cat", "cat, street"), ("all_cat", "cat, 4 sides")):
    w = lambda q: sum(r[k][q] * r["spots"] for r in R) / n.sum(); print(f"  {t:30s} seen {w('seen'):.2f}  within 1 m {w('right_place'):.2f}  called a person {w('called_person'):.2f}   villas {min(r[k]['seen'] for r in R):.2f} to {max(r[k]['seen'] for r in R):.2f}")
if len(sys.argv) > 2:
    H = [json.loads(l) for l in open(sys.argv[2]) if l.startswith("{")]; s = lambda q: sum(h[q] for h in H); print(f"3 people, a cat and a shoe together, {s('draws')} houses in {len(H)} villas: people found {s('people_found')} of {s('people')}, false people {s('false_people')}, cat called a person {s('cat_called_person')} times, cat seen {s('cat_seen')}")
