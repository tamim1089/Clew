# Clew

Clew helps a rescue team find people trapped inside a damaged building without going in first.

Two trucks park outside and send low-power radio (1 to 3 GHz, the same range as Wi-Fi) through the walls. From the echoes we draw a map of the walls and pick out people by the small movement of their breathing. A small drone then flies in through a door along a route planned on that map and carries a pod to the person.

Everything in this repository is a simulation. No hardware has been built yet. The idea is to test every part on a computer before buying anything.

![Wall map from two trucks, both floors](results/figures/e10_mirror.png)

## The five steps

1. **Scan.** Each truck carries a row of transmitters (one every 1 m) and receivers (one every 5 cm). It sweeps 1 to 3 GHz and records the echo between every transmitter and receiver.
2. **Map the walls.** Inside walls are assumed to run parallel or at right angles to the outer walls. Each wall then reflects like a mirror, so for every pair of antennas and every candidate wall line there is one spot where the echo must come from. We add the echoes at those spots. This is about 10 times faster than the standard point-by-point radar image (measured: 27.9 s against 273.7 s for 57,072 antenna pairs).
3. **Clean the map.** The echo that bounces off the ground before reaching a wall is predicted from the known outer walls and cut out. A wall inside the building counts only where the trucks on opposite sides both see it.
4. **Find people.** Two scans a moment apart are subtracted. Walls stay the same and a breathing chest moves a few millimetres, so the person stands out.
5. **Fly in.** The map becomes a grid of occupied, free and unknown cubes (20 cm). A path planner finds a route from the door to the person, and a drone model flies it with an estimated position, an onboard depth sensor and replanning.

Each truck works on its own clock. The two trucks need no cable or shared timing between them (experiment E8).

## Results so far (simulated)

All numbers below come from simulation (Sionna RT ray tracing of a two-floor, 12 m by 8 m building, no receiver noise unless stated).

| Part | Result |
|---|---|
| Wall map, two trucks driven round all four sides, smooth walls | wall error 0.5 to 2.6 cm, ghost walls 0 to 2.4%, missed wall 23% (ground floor) and 7.9% (first floor) |
| Same method on a second building it was not tuned on | within 4 points of the first building |
| People, two trucks south and north, legal power, receiver noise on | both people found within 0.16 m in 100 of 100 scans; false alarm in 4.3% of empty scans |
| Drone on a route planned on the true walls | 149 of 150 flights delivered at 2 m/s |
| Experiments meeting their requirement | 4 of 16 (run `python3 tools/verify.py status`) |

Open problems we are working on:

- Most inner walls on the ground floor are still missed.
- With edge diffraction switched on in the simulator, door frames and wall ends add ghost walls.
- The full chain from radar map to drone does not deliver yet, because a missed wall looks like free space.

The full log of every run, with commands, settings and pictures, is in [the plan, section 20](through-wall-rescue-plan.md). The current gate status is in [docs/STATUS.md](docs/STATUS.md). What each result takes from the simulator for free is listed in [docs/realism-register.md](docs/realism-register.md).

## Files

| Path | What it holds |
|---|---|
| `through-wall-rescue-plan.md` | The project plan: physics, experiments, decision log, and the progress log (section 20) |
| `design_draft.md` | The two-truck redesign: problem, goals, and the open choice of where the trucks go |
| `project-realism-review.md` | A 160-point review of what the simulation assumes |
| `GATES.md` | Pass or fail checks for every experiment |
| `sim/building.py` | The simulated building (walls, doors, floors, people); `CLEW_BLDG=2` gives a second building |
| `sim/e3_scene.py` | Builds the scene and runs the Sionna ray tracer |
| `sim/e10_specular.py` | Mirror wall imaging, ground-bounce cut, two-truck agreement |
| `sim/e4_image.py` | Standard radar image (back-projection) and the scoring used by every map |
| `sim/people2.py` | People detector with receiver noise and false-alarm counting |
| `sim/chain.py` | Map to path to drone flight, with no ground truth as input |
| `sim/e1_wall.py`, `sim/e2_breath.py` | gprMax tests: wall loss and a breathing target |
| `drone/` | Drone models (D0 to D3): six-degree-of-freedom flight, controller, door passes |
| `tools/verify.py` | Recomputes every gate from the stored results |
| `results/` | Small result files (JSON) and all figures (`results/figures/`) |
| `docs/research/` | Literature notes for the radar side and the mission side |

## Run it

You need Python 3.12 with numpy, scipy and matplotlib. The ray tracing also needs Sionna RT 2.2.1 (with Mitsuba and Dr.Jit) and an NVIDIA GPU. We used an RTX 5060 with 8 GB. The gprMax tests need gprMax 4.0.2.

```bash
# quick self-checks, no GPU needed
python3 sim/e10_specular.py check
python3 tools/verify.py status

# generate echo data for the building (GPU, several minutes per floor);
# writes to ~/clew/e3/
python sim/e3_scene.py people      # building with people, deterministic solver
python sim/e3_scene.py emptyD      # ground only, used as the background

# image the walls with two trucks and score both floors; writes to ~/clew/e4D/gated/
CLEW_DET=1 python sim/e10_specular.py fused

# redraw all figures
bash sim/figs/make_all.sh
```

Large data files (`.npz`, about 250 MB each) are not stored here. The commands above make them again.

## Sources

The mirror wall model follows Lagunas, Amin, Ahmad and Najar, "Determining building interior structures using compressive sensing", Journal of Electronic Imaging 22(2), 2013 ([open copy](https://orbilu.uni.lu/bitstream/10993/25000/1/DEFINITIU.pdf)). Every other source is listed in the plan's reading list (section 19) and in `docs/research/`.
