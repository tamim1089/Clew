# Clew: through-wall rescue system, project plan

Working file for Abdulrahman's project. Started 10 December 2026, rewritten the same evening with full engineering detail. Everything needed to plan, simulate and build the first versions is in this one file.

Name: **Clew**, chosen 10 December 2026. In the Greek myth, Ariadne gave Theseus a clew (a ball of thread) to find his way through the labyrinth and back; the English word "clue" comes from it. The project does the same: a preloaded thread through a building no one can see into. The Python environment on the PC is still called `sounding-env`; renaming it is optional.

Status on 10 December 2026: both simulators are installed and run on the RTX 5060 (experiment E0 done). Next is E1. The full record of what was done, what broke and how it was fixed is in section 20. Section 21 holds 14 research reports on the drone, with a summary (21.00) that corrects some earlier sections; read 21.00 before section 8. Section 22 lists the analyses and figures to make at each step, with the tools, so the work follows the same trial-and-error loop top labs use.

## 1. What this project is

### The problem

When a building is damaged by an earthquake, an explosion or a fire, rescuers stand outside and cannot see in. They do not know which corridors still exist, which stairs have fallen, or where the people are. Sending a person in is slow and may kill the rescuer too. Every minute matters: after about 48 hours, a trapped person's chance of survival is very small, and in a building that may collapse again, the useful window can be seconds.

Rescuers today have pieces of the answer. Handheld radars tell them someone is breathing behind a wall. Dogs find people by smell. Drones with cages fly in slowly, mapping as they go. Nobody gives them the whole inside of the building, from outside, fast enough to act on.

### The idea

Vehicles park or drive on all four sides of the building. They send radio waves through it. Some waves pass straight through to the vehicle on the other side; others bounce off walls and come back. From both, a computer builds a 3D grid of the inside: which small cubes of space are wall, which are open, which are unknown. On top of that grid it marks where people are, using their movement and breathing. A path-finder computes a route from an opening in the building to each person. A very fast drone, loaded with that route, carries water, a radio or a medical item to the person in about 10 seconds, before the building can change.

### One mission, step by step

| Time | What happens |
|---|---|
| 0 to 5 min | Vehicles arrive and park or drive on four sides. Their clocks and positions are synchronised (section 5.6). |
| 5 to 10 min | Each vehicle drives slowly along its side, scanning. Shadow-mode and echo-mode data are recorded. |
| 10 to 12 min | The computer builds the 3D grid (sections 5.7 to 5.10). |
| from 10 min, continuous | The people layer updates every few seconds (section 6). |
| when a person is found | A path is planned from the nearest opening to the person (section 7). |
| about 10 s | The drone flies outside to the opening at high speed, then inside along the path, and delivers its payload (section 8). |

The times are first guesses. Writing down the real ones is part of the work (section 9, timing budget).

### The four parts

1. **The building map.** A 3D grid of the inside, made from outside, with nothing placed inside.
2. **The people layer.** Where people are: walking, still but breathing, or not moving at all.
3. **The path.** A route through the grid that a fast drone can actually fly.
4. **The drone.** Extremely fast outside (target 120 km/h), sharp and safe inside, and able to know where it is.

### What is new

Every piece has been shown somewhere (section 3). The new part is the whole chain: a full multi-floor 3D map plus people plus a flyable path, from outside only, driving a fast drone. Inside that chain there are smaller new ideas worth papers on their own, listed in section 14.

### What success looks like

- **Version 1, simulation (December 2026).** A fake building is mapped from four sides in simulation. The map is scored against the true building. A path is found to a hidden person and does not cross any true wall. A simulated drone flies it within 10 seconds.
- **Version 2, lab.** One real wall imaged with a cheap software radio. One real fast drone built and flown in the open, then along a fixed path through a netted test course.
- **Version 3, field.** A real small building, with permission, scanned from outside, and a drone flying a planned path inside it.

### What this is not

It is a rescue tool. The same technology could be used to watch people or plan a raid. This file keeps every design decision and every pitch aimed at search and rescue (section 13).

## 2. How to work on this file

- Simulate before buying. Every hardware idea gets tested on the computer first. The first phase costs nothing.
- Always score against the truth. In simulation you build the fake building yourself, so you know the right answer. Every method gets a number, never just a nice-looking picture.
- Change one thing at a time. Frequency, truck positions, wall material, method. One per experiment.
- The process is part of the output. For every experiment, keep a log: what you ran, which tool, settings, the picture it produced, and what you learned. These logs become the paper's methods section.
- Build on human research. Each step names the paper it borrows from. Your contribution is the part marked as missing.
- "Your call" marks a decision Abdulrahman makes. This file gives options and evidence. It does not decide for him.

### For any AI agent working from this file

- Do not shrink the drone to "a normal quadcopter" by default. Section 8.3 lists non-standard options (gas jets, canted rotors, launch assist, tethers, two-stage vehicles). Before recommending a design, compare at least three of them with numbers, and say which physics limit decides the winner.
- Do not invent results. If a number comes from a guess, label it a guess. If it comes from a paper, name the paper.
- Show the work: every simulation run gets a log entry in section 20 with the command, the settings, the output file and a picture.
- Ask before spending money, sending anything outside the PC, or changing anything outside the project folders.
- Keep the wording plain. Abdulrahman reads short, plain sentences. No em dashes.

## 3. What already exists (December 2026)

Each piece exists somewhere. No published work found joins all of them with nothing placed inside the building.

**Mapping a building from outside**
- DARPA's VisiBuilding program (US military) aimed to map building insides from outside. It named three needs: how signals get into buildings, where to put the sensors, and computer models that rebuild the 3D inside. Military results are often not public.
- Lawrence Livermore patent US8207886: the floor plan is found by moving a radar array around the outside of the building.
- Canada's DRDC: radar mounted on a truck, looking sideways, driven past a building (0.85 to 2.71 GHz), with lidar and motion sensors on board. They also built an automatic detector for still people in 3D through-wall images.
- US Army Research Lab: computer studies of 3D radar images of a whole building.
- Cranfield University: radar receivers spread around a scene (multistatic). In their test, a wall was missed because no radar position faced it straight on. Four sides fix this.
- MIT Lincoln Lab: through-wall radar at 2 to 4 GHz, about 1 W, locating moving and still people through 10 and 20 cm concrete.
- Wall-drawing methods from radar images: minimum spanning tree method (2014), sparse methods that use building rules (walls straight and parallel, by Lagunas, Amin and others), CWSNet neural network (2026).
- The standard textbook is Amin (editor), *Through-the-Wall Radar Imaging*, CRC Press, 2011.

**Wi-Fi only**
- Mostofi lab, UC Santa Barbara: two drones fly outside a closed brick house; one sends Wi-Fi, the other measures signal strength; they build a 3D image. The space was small (about 3 m by 3 m by 0.4 m). Earlier versions used two ground robots with an ordinary router and Wi-Fi card. Their data is public.
- University of Utah (Wilson and Patwari): a ring of 34 cheap radios around a room tracked a walking person behind a brick wall to about 1 m. This is radio tomographic imaging.
- MIT Wi-Vi and RF-Capture: track people and even rough body shape through a wall, from one side.

**From inside or with help placed inside**
- ThruMapper (UCL): draws floor plans through walls from a cart rolled along corridors.
- MIT MiFly and MiNav: drones locate themselves indoors by radar to within about 7 to 9 cm, but need small tags placed in the building.

**Fast drones**
- Agilicious (University of Zurich, open source): 750 g, thrust about 5 times its weight, 131 km/h top speed, 0 to 100 km/h in about 1 s.
- Swift (University of Zurich, *Nature* 2023): beat human champions at drone racing using only onboard sensing. 870 g, thrust 4.1 times its weight, about 40 ms from seeing to acting.
- SUPER (University of Hong Kong, *Science Robotics* 2025): over 20 m/s (72 km/h) through cluttered forests and indoor spaces using lidar, including complete darkness; avoids wires 2.5 mm thick.
- Ordinary 5-inch FPV racing drones reach about 150 km/h; tuned custom builds pass 200 km/h.

**Products**
- Camero Xaver family (Israel): through-wall radar at 3 to 10 GHz. The long-range model finds living people from more than 100 m away but does not draw a floor plan.

**Missing, and your opening:** a full multi-floor 3D map plus people plus path, from outside only, used to guide a fast drone.

## 4. The physics you need (plain version)

**Radio waves and walls.** Radio waves pass through brick, concrete and drywall, but lose strength each time. Metal stops them almost completely. Strength loss is measured in dB: every 10 dB means 10 times weaker, 20 dB is 100 times, 30 dB is 1,000 times.

**Lower frequency goes through better.** Heavy concrete loses about 23 dB at 2.4 GHz and about 44 dB at 5 GHz in measurements. Metal-coated windows lose 20 to 45 dB. So building-mapping radars use low frequencies, about 1 to 3 GHz.

**An echo is very weak.** A signal that goes into a room and comes back crosses the wall twice. MIT measured it at 1,000 to 100,000 times weaker.

**Bandwidth decides how sharp the map is in depth.** Bandwidth is how wide a range of frequencies you send. The depth sharpness (range resolution) is

$$\Delta R = \frac{c}{2B}$$

where $c$ is the speed of light ($3 \times 10^8$ m/s) and $B$ is the bandwidth in hertz. With $B$ = 1 GHz, $\Delta R$ is 15 cm. Normal Wi-Fi channels (20 to 160 MHz) give about 1 to 7.5 m, which is far too blurry to place walls by echo time. This is why serious building radars do not use Wi-Fi chips.

**Two ways to sense a building.**
- *Shadow mode* (transmission, like a medical CT scan): one truck sends, the opposite truck listens. Walls and objects in between weaken the signal. Many paths from many angles let a computer rebuild what is in the way.
- *Echo mode* (reflection, radar): each truck sends and listens to echoes, and trucks also listen to each other's signals (multistatic). A flat wall reflects strongly only when a radar faces it straight on, like a mirror. Room corners send echoes back from almost any angle. Four sides means every wall faces some truck.

**Moving makes a long antenna.** A truck driving slowly along a side records echoes at many points. The computer combines them as if one very long antenna had been used. This is SAR (synthetic aperture radar), and it gives sharpness along the building's side. A tall column of antennas on the truck gives sharpness in height, so floors can be separated.

**Ghosts.** Echoes bounce between walls before coming back, and the computer places them in the wrong spot, making walls that do not exist. Building rules (walls are straight, meet at right angles, floors are flat) help remove them.

## 5. Part A: the building map

### 5.1 Targets

Starting targets. They are guesses to test, and changing them is your call; write the reason in the decision log.

| Quantity | Starting target | Why |
|---|---|---|
| Cube (voxel) size | 20 cm | Small enough that a 60 cm doorway is three cubes wide |
| Wall position error | under 30 cm | Smaller than the drone's safety margin (section 7) |
| Missed walls | under 5% of true wall length | A missed wall is a crash |
| Ghost walls | under 10% | A ghost wall only blocks a path, which is safer than a missed wall |
| Building size | 20 m by 20 m, 3 floors | A small apartment block or school wing |
| Scan time | under 10 minutes | Rescue time matters |

### 5.2 What walls are made of

Radio engineers describe a material by two numbers. **Relative permittivity** $\varepsilon_r$ says how much the material slows the wave (the wave moves at $c/\sqrt{\varepsilon_r}$). **Conductivity** $\sigma$ (siemens per metre) says how much energy the material eats. The international standard ITU-R P.2040 gives both as simple formulas of frequency $f$ in GHz:

$$\varepsilon_r = a\, f^{\,b} \qquad \sigma = c_m\, f^{\,d}$$

(here $c_m$ is the table's third number, not the speed of light). Sionna RT uses these same material models.

| Material | $a$ | $b$ | $c_m$ | $d$ | Valid range |
|---|---|---|---|---|---|
| Concrete | 5.24 | 0 | 0.0462 | 0.7822 | 1 to 100 GHz |
| Brick | 3.91 | 0 | 0.0238 | 0.16 | 1 to 10 GHz |
| Plasterboard | 2.73 | 0 | 0.0085 | 0.9395 | 1 to 100 GHz |
| Wood | 1.99 | 0 | 0.0047 | 1.0718 | 0.001 to 100 GHz |
| Glass | 6.31 | 0 | 0.0036 | 1.3394 | 0.1 to 100 GHz |
| Metal | 1 | 0 | $10^7$ | 0 | 1 to 100 GHz |

**How much a wall eats.** For materials that lose energy slowly, the loss per metre is approximately

$$\alpha \approx \frac{\sigma}{2}\sqrt{\frac{\mu_0}{\varepsilon_0\,\varepsilon_r}} = \frac{\sigma}{2}\cdot\frac{377}{\sqrt{\varepsilon_r}} \quad \text{(nepers per metre; multiply by 8.686 for dB per metre)}$$

Worked numbers from the table:

| Material | Frequency | Loss per metre | Loss through a typical wall |
|---|---|---|---|
| Concrete | 1 GHz | 33 dB/m | 6.6 dB through 20 cm |
| Concrete | 2 GHz | 57 dB/m | 11.4 dB through 20 cm |
| Concrete | 3 GHz | 78 dB/m | 15.6 dB through 20 cm |
| Concrete | 5 GHz | 116 dB/m | 23.3 dB through 20 cm |
| Brick | 2 GHz | 22 dB/m | 4.4 dB through 20 cm |
| Plasterboard | 2 GHz | 16 dB/m | 0.2 dB through 1.25 cm |

This table is the reason to work at 1 to 3 GHz. Real concrete with steel bars (rebar) and moisture loses more; treat these as best cases.

### 5.3 What happens at the face of a wall

At each surface, part of the wave bounces back and part goes through. For a wave hitting the wall straight on, the bounced fraction of the wave's amplitude is

$$\Gamma = \frac{1 - \sqrt{\varepsilon_r}}{1 + \sqrt{\varepsilon_r}}$$

For concrete ($\varepsilon_r = 5.24$), $\Gamma \approx -0.39$. That means about 15% of the power bounces back (8.1 dB down) and about 85% enters (0.7 dB lost per surface). The bounced 15% is the wall echo you see in echo mode; the 85% carries on to show you what is behind.

**Walls shift everything behind them.** Inside the wall the wave is slower, so anything behind it looks farther away than it is. The extra apparent distance for one straight crossing of a wall of thickness $d$ is

$$\Delta = d\left(\sqrt{\varepsilon_r} - 1\right)$$

For 25 cm of concrete, $\Delta \approx 32$ cm. Behind two walls, about 64 cm. If the imaging does not correct for this, every inner wall is drawn in the wrong place, by more than the 30 cm target. At an angle, the wave also bends at each surface (Snell's law: $\sin\theta_1 = \sqrt{\varepsilon_r}\,\sin\theta_2$), which changes both the path and the delay. Correcting for this is called wall compensation (Amin, chapter on wall effects). Since the outer walls are seen first, a working method is: estimate the outer wall's thickness and permittivity from its own front and back echoes, correct the delays, then move inward one layer at a time.

### 5.4 Is the echo strong enough? (link budget)

The radar equation for a sender and a receiver in different places (bistatic) gives the received power:

$$P_r = \frac{P_t\, G_t\, G_r\, \lambda^2\, \sigma_{rcs}}{(4\pi)^3\, R_t^2\, R_r^2} \cdot \frac{1}{L_{walls}}$$

where $P_t$ is sent power, $G_t$ and $G_r$ are antenna gains, $\lambda$ is wavelength, $\sigma_{rcs}$ is the target's radar cross section (how big it looks to radar; a person is roughly 0.5 to 1 m²), $R_t$ and $R_r$ are the distances from sender and receiver to the target, and $L_{walls}$ is the total wall loss.

Worked example: 2 GHz ($\lambda$ = 15 cm), antennas of 10 dBi each, sent power 1 mW (0 dBm), a 1 m² target 15 m from each antenna, behind one 20 cm concrete wall crossed twice (about 26 dB total with surface losses). The received power is about −102 dBm.

Noise is $kTB$ plus the receiver's noise figure. With a 1 GHz wide receiver and a 6 dB noise figure, noise is about −78 dBm, so this echo is 24 dB below the noise. That looks hopeless, and it is why stepped-frequency radar is the right choice for a cheap build:

- A stepped-frequency radar sends one frequency at a time and listens with a very narrow filter, say 10 kHz. Noise in 10 kHz is about −128 dBm. The same echo is now 26 dB above the noise for each step.
- Adding up 400 frequency steps coherently gains another 26 dB.
- Adding up 100 positions along the truck's path (SAR) gains another 20 dB.

**Legal power is lower than in this example.** In the US, wide-band imaging devices are limited to an average of −41.3 dBm per MHz radiated. Over 1 GHz that is about −11 dBm total, 21 dB less than the example. The processing gains above still leave margin through one or two walls, but not through five. This is the physics behind "the deep middle of big buildings stays unknown". In the UAE, check TDRA's limits before any real transmission.

### 5.5 Sharpness and sampling

**Depth sharpness:** $\Delta R = c/2B$ (section 4).

**Sharpness along the truck's path (cross-range):** for a SAR track of length $L$ looking at a point at distance $R$,

$$\delta x \approx \frac{\lambda R}{2L}$$

At 2 GHz, $R$ = 20 m, $L$ = 10 m: $\delta x \approx$ 15 cm. The same formula with the height of the antenna column gives height sharpness: a 2 m column gives about 75 cm at 20 m. That separates floors 3 m apart; a table would be a blur.

**How close the measurement points must be.** If positions along the track are too far apart, false copies of objects appear (aliasing, called grating lobes for arrays). With wide antennas the safe spacing is about a quarter wavelength of the highest frequency: at 3 GHz, 2.5 cm. A truck at 1 m/s must take 40 full measurements per second.

**How fine the frequency steps must be.** A stepped-frequency radar with step size $\Delta f$ can only measure distances up to

$$R_{max} = \frac{c}{2\,\Delta f}$$

before echoes wrap around and appear closer. For $R_{max}$ = 60 m, $\Delta f$ = 2.5 MHz, so 1 GHz of bandwidth needs 400 steps. 400 steps × 40 measurements per second = 16,000 frequency steps per second per receiver. This number decides which software radio is fast enough (section 12), and how slowly the truck must drive. These are coupled: write the chain of numbers in your log when you choose hardware.

### 5.6 Clocks and positions

**Shared clocks.** Combining signals from different trucks "coherently" (adding wave peaks to peaks) needs their clocks to agree to a small part of one wave cycle. A timing error $\delta t$ causes a phase error

$$\delta\phi = 2\pi f\, \delta t$$

To keep $\delta\phi$ under $\pi/8$ at 2 GHz, $\delta t$ must be under about 31 picoseconds. GPS-disciplined clocks agree to tens of nanoseconds; White Rabbit over fiber reaches below a nanosecond. Neither reaches 31 ps directly. Two ways around this:

- Combine coherently within one truck (its own antennas share one clock), and combine across trucks by adding image strengths (incoherently), which needs only nanosecond timing.
- Use the direct signal from one truck to another, through or around the building, as a time reference and correct each measurement against it. Passive radar systems use this trick.

Which of these to use is your call, and testing both in simulation (add a random clock error to each truck) is a good experiment.

**Antenna positions.** For coherent SAR, each antenna position must be known to about $\lambda/8$: under 2 cm at 2 GHz. RTK GPS gives 1 to 2 cm in open sky, which is borderline. Add the motion sensor and lidar, and use "autofocus" algorithms that sharpen the image by searching for small position corrections.

### 5.7 Turning echoes into a 3D image (back-projection)

Back-projection is the standard and simplest way to form a radar image. For every voxel $\mathbf{p}$ in the grid, and every sender, receiver and track position, compute the delay $\tau$ an echo from $\mathbf{p}$ would have (including the wall shifts from 5.3), pick the recorded signal at that delay, undo its phase, and add:

$$I(\mathbf{p}) = \sum_{\text{positions}}\ \sum_{tx,\,rx} s_{tx,rx}\big(\tau_{tx,rx}(\mathbf{p})\big)\; e^{\,j 2\pi f_c\, \tau_{tx,rx}(\mathbf{p})}$$

where $f_c$ is the centre frequency. Real objects add up strongly; empty space adds up to noise.

Cost: a 20 m × 20 m × 10 m building in 5 cm voxels is 32 million voxels. With 4 sides and 400 positions each, that is about 51 billion multiply-adds. A GPU does this in seconds to minutes, so back-projection fits on your RTX 5060. Start with 2D slices.

### 5.8 Shadow mode math (radio tomography)

From Wilson and Patwari. Each sender–receiver pair gives one measurement: how much weaker the signal arrived than it would through empty air. Split the building into voxels, each with an unknown loss $x_j$. Each pair's loss is a weighted sum of the voxels near the straight line between them:

$$y_i = \sum_j W_{ij}\, x_j + n_i \qquad\text{or}\qquad \mathbf{y} = W\mathbf{x} + \mathbf{n}$$

A common weight model: $W_{ij} = 1/\sqrt{d_i}$ if voxel $j$ lies inside a thin ellipse around the line (sum of its distances to both ends is less than the line length $d_i$ plus a small width $\lambda_w$), and 0 otherwise.

There are far fewer measurements than voxels, so the problem has many answers. Choose the smooth, small one (Tikhonov regularisation):

$$\hat{\mathbf{x}} = \left(W^{T}W + \alpha\, Q^{T}Q\right)^{-1} W^{T}\mathbf{y}$$

where $Q$ measures roughness and $\alpha$ sets how much smoothness you prefer. Mostofi's lab used a better wave model (the Rytov approximation) and total-variation methods that prefer sharp edges, which suit walls.

What shadow mode gives you that echo mode does not: it sees walls that face no truck, and it measures total loss along a line, which tells you how much material lies between two trucks.

### 5.9 Joining the evidence (occupancy grid)

From mobile robotics (Moravec and Elfes, 1985; Elfes, 1989). Each voxel stores the log-odds that it is solid:

$$L(v) = \log\frac{p(\text{solid})}{1 - p(\text{solid})}$$

Start every voxel at $L = 0$ (unknown: 50/50). Each piece of evidence adds its own log-odds: a strong echo at a voxel adds a positive amount; a shadow-mode line that arrived barely weakened adds a negative amount to every voxel along it (that line is probably open); people walking through a voxel add a large negative amount (it is open). After all evidence, mark voxels: wall if $L$ is above a threshold, open if below another, unknown between. The thresholds are your call and should be set from the simulation scores.

This framework is the natural home for your fusion idea, because it treats every sensing mode as one more piece of evidence, and the weights can be learned from simulation.

### 5.10 From image to walls

Options, from simple to ambitious:

1. **Threshold the image** and clean it with building rules: walls are straight, mostly meet at right angles, and run floor to ceiling.
2. **Line and plane fitting** (Hough transform, RANSAC) on the strong voxels.
3. **Graph methods from corners** (minimum spanning tree, 2014).
4. **Sparse methods with a dictionary of wall shapes** (Lagunas, Amin and others).
5. **Neural networks** trained on simulated buildings (CWSNet, 2026). Your simulator can make thousands of training buildings.
6. **Fit a building model to the raw signals** with a differentiable simulator. Describe the building by a few numbers $\theta$ (wall positions, thicknesses, materials, door gaps), simulate the signals $s(\theta)$ with Sionna RT, and minimise

$$\mathcal{L}(\theta) = \sum \left| s_{measured} - s(\theta)\right|^2 + \beta\, R(\theta)$$

where $R(\theta)$ rewards building-like shapes. Start from the answer of option 1 or 2, because this kind of fitting gets stuck in wrong answers if started far away. This could be the core of your paper.

### 5.11 Known ways it fails

- **Metal:** rebar meshes, metal doors, coated windows, elevator shafts and ducts block or mirror the signal.
- **Ghosts:** multiple bounces create false walls; corners and parallel walls are the worst.
- **The deep middle:** after several walls, the signal is below the legal power budget (5.4).
- **Water:** wet walls and pipes lose much more.
- **Rubble:** a collapsed building is not made of straight walls; building rules stop helping.
- **Floors:** floor slabs are thick concrete with rebar; seeing upper floors from the ground is weak. A drone or a raised antenna helps.

### 5.12 Missing pieces (your research)

- Full multi-floor 3D, not 2D floor plans.
- Fusing four sides plus shadow mode plus echo mode into one grid (5.9).
- Wall compensation layer by layer for a whole building (5.3).
- The deep middle of large buildings.

## 6. Part B: the people layer

**Walking people.** A moving object shifts the echo's frequency (Doppler effect):

$$f_D = \frac{2v}{\lambda}$$

A person walking at 1 m/s at 2 GHz gives 13 Hz. To see it, subtract the still building: for each range position, remove the average signal over a few seconds. What remains is what moved. This is called clutter removal or moving target indication.

**Still but alive.** Breathing moves the chest a few millimetres; the heartbeat moves it less than one. A movement $\Delta d$ changes the echo's phase by

$$\Delta\phi = \frac{4\pi\, \Delta d}{\lambda}$$

At 2 GHz, 5 mm of breathing gives 0.42 radians, easy to measure. 0.5 mm of heartbeat gives 0.04 radians, hard but possible with a strong signal. Breathing is 0.1 to 0.5 Hz, heartbeat 0.8 to 2 Hz. To tell frequencies apart by $\Delta f$, you must watch for $1/\Delta f$ seconds, so measuring a breathing rate to 0.03 Hz takes about 30 seconds of unbroken data. MIT Lincoln Lab's MURMUR finds breathing under rubble through concrete, wood and rebar, and measures rate and depth for triage. Camero's long-range unit lists a minimum target speed of 0 m/s.

**People or animals.** Walking: two legs and four legs make different Doppler patterns (micro-Doppler). Still: breathing and small-movement patterns reached about 86% for humans and 84% for dogs through a wall in one study. Small animals breathe much faster. Another method compares how much of the motion comes from breathing versus heartbeat.

**Not moving at all (unconscious with very shallow breathing, or dead)**
- Their phone: a German rescue agency survey found 80% of people pulled from rubble had their phone. A drone or truck acting as a fake cell tower makes phones connect and locates them (EU MOBNET, Centum Lifeseeker, SARDO). Rubble echoes can give wrong positions. This needs a licence and coordination with the phone network.
- Smell: cadaver dogs are still one of the best tools; electronic noses are being developed.
- Shape: a human-sized blob in a 3D radar image (DRDC's automatic detector). Hard in rubble.
- Ground-penetrating radar: only less than about 50 cm deep.

**The link to Part A.** Where people walk through a wall line, there is a door. Where they move between floors, there are stairs. Feed this into the occupancy grid as strong "open" evidence (5.9).

**Priority.** The living come first. After about 48 hours, a buried person's chance of survival is very small.

## 7. Part C: from map to path

1. **Mark each cube:** wall, open, unknown, person.
2. **Grow walls (inflation).** The drone is not a point. Grow every wall and unknown cube by the drone's radius plus a margin for map error and flying error: $r_{inflate} = r_{drone} + e_{map} + e_{track}$. With a 15 cm drone radius, 30 cm map error and 10 cm tracking error, that is 55 cm on each side, so a doorway must be at least 1.1 m wide to pass. Many doors are 80 to 90 cm. This is a real conflict: smaller drone, better map, or better tracking. Your call, but write down which.
3. **Unknown cubes:** blocked, or allowed at a high cost. Your call.
4. **Find the path** with A* on the 3D grid. A* is a shortest-path search that looks at promising directions first, using the straight-line distance to the goal as a guide.
5. **Turn the path into a flight.** A list of cubes is not something a drone can fly. Fit a smooth trajectory through it: minimum-snap trajectories (Mellinger and Kumar, 2011) are smooth and standard; time-optimal trajectories (Foehn and others, *Science Robotics* 2021) use the drone's full thrust and are the fastest possible, but leave no margin.
6. **Speed limits come from geometry.** With braking and turning acceleration $a$:
   - On a straight segment of length $L$ that starts and ends slow, the top speed is about $\sqrt{aL}$. With $a$ = 30 m/s² (about 3 g): 12 m/s on a 5 m corridor, 17 m/s on 10 m, 24 m/s on 20 m.
   - Around a corner of radius $r$, speed is limited to $\sqrt{a r}$: about 4 m/s for a 0.5 m radius, 5.5 m/s for 1 m.
7. **Score:** does the flight pass through any true wall of the fake building? What is the smallest gap? How long does it take?
8. **Replanning.** If the people layer moves a person, or a part of the building collapses, the path must be recomputed in under a second. A* on a 20 cm grid of a small building is fast enough; measure it.

## 8. Part D: the drone

This section is written as if you were an engineering student building a very fast drone for the first time: what to decide, what to calculate, what to buy, what to test, and what usually goes wrong.

### 8.1 Requirements

Starting requirements, to be changed by you with reasons in the decision log:

| Requirement | Target | Why |
|---|---|---|
| Top speed (outside, straight line) | 120 km/h (33 m/s) | Cross the open ground to the building in 2 to 3 seconds |
| Mission time | under 10 s from launch to person | The building may change |
| Indoor speed | as fast as the geometry allows (section 7, step 6) | Corners, not top speed, decide indoor time |
| Lateral response | sideways force within about 20 ms of the command | Dodge something the map got wrong |
| Size | fits through an 80 cm door with margin | Common door width |
| Payload | 70 to 90 g talk-and-locate kit on the first flight; water on a second flight (see 21.9) | Something useful, light enough to keep speed |
| Navigation | flies a preloaded path, corrected by outside tracking and onboard sensors | No GPS indoors |
| Survives | light bumps at low speed | Map errors will happen |

### 8.2 Where speed actually helps

A worked mission: 60 m of open ground from the launch truck to a window or door, then 30 m inside with three corners, using a drone with 4 to 5 times more thrust than weight.

**Outside.** From the numbers in 8.4: about 1 s and 18 m to reach 33 m/s, about 0.7 s cruising, then about 1 s and 18 m to brake down to about 5 m/s to pass the opening. Total about 2.7 s.

**Inside.** Four straight segments of about 8 m each, starting and ending near 4 m/s at corners, peaking near 15 m/s: about 0.8 s each. Three corners at about 4 to 5 m/s: about 0.3 s each. Total about 4 s.

**Total about 7 s**, plus decision and launch time. So the 10 s goal is reachable on paper.

What this shows: the 120 km/h top speed only matters on the open ground outside. Inside, time is decided by how hard the drone can brake and turn, and how small a corner radius it can fly safely. A drone with a higher top speed but the same braking would not be faster indoors. This is the first design insight, and it is worth checking yourself with the formulas in section 7, step 6, before trusting it.

### 8.3 Think outside the box first

Before choosing the normal four-propeller drone, compare these ideas with numbers. The physics limits that decide between them are momentum (8.4), energy, response time, and what happens in dust and smoke.

| Idea | How it works | What it gains | What it costs | Grounded in |
|---|---|---|---|---|
| Racing quadcopter | Four fixed propellers, tilts to move | Proven 130 to 200 km/h; cheap; open-source designs exist | Must tilt before moving sideways (about 50 to 150 ms) | Agilicious, FPV racing |
| Canted-rotor hexacopter | Six propellers tilted at fixed angles; pushes sideways without tilting | Instant sideways force | Some thrust wasted fighting itself; less top speed | Rajappa 2015, Rashad 2017 |
| Omnidirectional cube | Eight propellers facing many directions | Moves and turns any way | Needs reversible motors; heavy; slow at top speed | ETH Omnicopter |
| Quad plus gas jets | Normal quad, plus small cold-gas jets for side kicks | Side force in under a few milliseconds | Gas runs out fast; tank weight; jets blow dust | MIT TALARIS hopper, spacecraft thrusters |
| Launch assist | A pneumatic launcher on the truck throws the drone at speed | Saves about 1 s and battery; no climb-out | A launcher to build safely; aiming | Catapult launch of fixed-wing drones |
| Two-stage | A fast carrier drone reaches the opening and drops a small agile drone inside | Each vehicle does one job well | Two vehicles, a release mechanism | Mother and child robot systems |
| Fiber tether | A thin optical fiber from the truck | Data link through walls never drops | Snags on corners at speed | Fiber-guided drones |
| Collision-tolerant shell | A cage or rolling shell that bounces off walls | Map errors become bumps, not crashes | Drag at speed (8.4) | Flyability Elios |
| Insect-scale | Tiny flapping robot | Extremely agile | Carries nothing yet | MIT insect robot |

A strong candidate design is a combination: **a racing-class quadcopter for speed, launched from the truck, with small canted rotors or gas pods for instant sideways corrections, and a light shell that only covers the front.** Whether that combination beats a plain racing quad is exactly what the simulation (D experiments, section 10) should decide.

### 8.4 The physics of a fast drone

All numbers below are for a 0.9 kg drone unless stated.

**Weight:** $W = mg = 0.9 \times 9.81 \approx 8.8$ N.

**Thrust-to-weight ratio (TWR):** maximum thrust divided by weight. Agilicious has about 5, Swift 4.1, a typical 5-inch racing drone 8 to 12 without payload. Higher TWR means faster speed-up, braking and turning.

**Drag at speed:**

$$F_D = \tfrac{1}{2}\,\rho\, C_D A\, v^2$$

with air density $\rho \approx 1.2$ kg/m³, $C_D A$ the drag area (drag coefficient times frontal area) and $v$ the speed. At 33 m/s, $\tfrac{1}{2}\rho v^2 \approx 667$ Pa.

| Drag area $C_D A$ | Example | Drag at 120 km/h | Thrust needed | Tilt angle |
|---|---|---|---|---|
| 0.01 m² | streamlined racing body | 6.7 N | 11.1 N (TWR 1.25) | 37° |
| 0.02 m² | normal frame with payload | 13.3 N | 16.0 N (TWR 1.8) | 56° |
| 0.03 m² | full protective cage | 20.0 N | 21.8 N (TWR 2.5) | 66° |

At top speed the drone flies tilted forward so the thrust both holds it up and pushes against drag. A full cage costs as much drag as two extra drones. This is why a front-only shell or a removable cage matters.

**Speeding up.** With 35 N of thrust and modest drag, the drone reaches 33 m/s in about 1.0 s over about 18 m (numerical result from the equations above). Agilicious measured 0 to 100 km/h in 1.01 s, which matches.

**Braking.** Braking distance from speed $v$ at deceleration $a$:

$$d = \frac{v^2}{2a}$$

From 33 m/s at 3 g (30 m/s²): 18 m. At 4 g: 14 m. A drone cannot enter a building at full speed. It must plan to brake 15 to 20 m before the opening.

**Response delay.** A quadcopter cannot push sideways until it has tilted. The motors themselves take time to change speed: Agilicious measured a motor time constant of about 39 ms. Add tilting, and a sideways push starts roughly 50 to 150 ms after the command. At 10 m/s, 100 ms is 1 m travelled before the correction starts, which is the whole margin in a doorway.

**Seeing delay.** Swift's whole loop from camera to motors took about 40 ms. At 33 m/s, 40 ms is 1.3 m flown blind. Motion blur: a 1 ms camera exposure at 33 m/s smears the image by 3.3 cm.

**Battery current, not energy, is the limit.** A racing drone at full throttle draws on the order of 100 to 200 A from a 6-cell battery. A 30-second mission uses only about 25 Wh even at 3 kW, which a small battery holds. So the battery is chosen for how much current it can deliver without its voltage collapsing (C rating, 8.6), not for capacity.

### 8.5 Getting sideways force fast: three ways compared

**1. Tilt the whole drone (normal quadcopter).** All thrust available, so the strongest sideways force, but it arrives 50 to 150 ms late.

**2. Canted rotors.** Tilt each rotor by a fixed angle $\theta$. In hover, the sideways parts cancel and waste thrust: the useful vertical thrust falls by the factor $\cos\theta$. At $\theta = 15^\circ$, about 3.4% is wasted, and each rotor can give a sideways push of up to $\sin 15^\circ \approx 26\%$ of its thrust. Small cant angles give useful instant sideways force for a small price. Large angles (30° and more) are what full omnidirectional designs use, and they cost much more efficiency and top speed. The best angle for your mission is a good optimisation problem (Rashad and others did this for a different goal).

**3. Cold gas jets.** Compressed gas released through a nozzle. A small fast valve opens in under 1 ms (Lee Company valves used on the Prox-1 spacecraft thruster). The total push a gas supply can give is its impulse:

$$I = m_{gas}\, g_0\, I_{sp}$$

where $g_0 = 9.81$ m/s² and $I_{sp}$ is the specific impulse (about 50 to 70 s for cold gases). A 12 g CO₂ cartridge gives about 6 to 8 N·s. On a 0.9 kg drone that is a total speed change of about 7 to 8 m/s, summed over all kicks. Enough for a few emergency side-steps, far too little to fly on. Hovering on cold gas alone for 10 s would burn about 15% of the drone's mass in gas, plus the tank.

**Conclusion to test:** for a drone with TWR 4 to 5, gas jets do not add much force; their value is speed of response (about 1 ms versus about 100 ms). Simulation experiment D3 (section 10) should measure whether that 100 ms changes the crash rate in a doorway with map error. If it does not, drop the gas and keep the design simple.

### 8.6 Baseline design to start from

Update from 21.13 and 21.00: Agilicious's code is not freely available (access request, academic licence). Use its published numbers as the reference, and build the software on ArduPilot plus your own small simulator. The research reports also point to 4.5 to 5-inch propellers, a front bumper instead of a cage, and a radar-based sensor core; see the table in 21.00.

Start from what is proven and open: the Agilicious design from the University of Zurich (750 g, TWR about 5, 131 km/h, open hardware and software). Build version 1 as a plain racing-class quadcopter. Add sideways authority only in version 2, after D3 says which kind.

| Part | What to choose | Numbers to check |
|---|---|---|
| Frame | 5-inch racing frame, carbon fibre, low frontal area | Arm thickness (5 mm or more survives crashes), weight under 150 g |
| Motors (4) | Brushless, size around 2207 to 2306 | KV matched to battery: KV × voltage sets maximum RPM; 6-cell builds use lower KV (about 1,700 to 2,000) |
| Propellers | 5.1-inch, 3 blades, polycarbonate | Higher pitch gives top speed but more current; balance them |
| ESC (motor controller) | 4-in-1 board, 50 to 60 A per motor, bidirectional DShot | Rated above your measured current with margin |
| Battery | 6-cell LiPo, 1,100 to 1,500 mAh, high C rating | Max current = capacity in Ah × C rating; real ratings are often exaggerated, so trust test data |
| Flight controller | H7 processor board | Runs Betaflight or ArduPilot; has a blackbox log |
| Onboard computer | NVIDIA Jetson (Agilicious used a TX2; newer Orin-class modules are lighter and faster) | Weight with carrier board; power draw; heat |
| Sensors | Downward camera (optical flow), lidar or depth camera, event camera (optional) | Rate, latency, weight |
| Radio | Long-range control link plus a separate data link to the trucks | Works through one wall at 30 m |
| Payload holder | Small hook or clamp released by a servo | Keeps the centre of gravity at the middle |

**Software stack options.** Betaflight for the first manual flights (simple, very responsive); ArduPilot or PX4 for autonomous missions and logging; Agilicious software for agile autonomous flight (model predictive control, MPC: the computer predicts the next fraction of a second and picks the best motor commands). Starting point: Betaflight to learn the airframe, then Agilicious or PX4 for autonomy.

**Mass budget (fill this in from real parts):**

| Item | Target mass |
|---|---|
| Frame | 120 g |
| Motors | 4 × 33 g |
| ESC, flight controller, radio | 40 g |
| Battery | 220 g |
| Onboard computer and sensors | 150 g |
| Front shell | 50 g |
| Payload | 100 g |
| Wires, screws, mounts | 40 g |
| **Total** | **about 850 g** |

Then measure thrust on a thrust stand (8.10) and compute the real TWR. If it is under 4 with payload, something has to go.

### 8.7 Knowing where it is inside

Inside a building there is no GPS, and the compass is wrong near steel. Turn the compass off for indoor flight.

- **Outside-in tracking.** The trucks' radars see the drone as a strong moving target. They send position fixes by radio. Accuracy and delay must be measured; a fix that arrives 100 ms late is 1 to 3 m old at speed.
- **Onboard estimation.** Combine the motion sensor (IMU) with a camera (visual-inertial odometry, VIO) or with lidar. Agilicious tested VIO up to 7 m/s; SUPER flew over 20 m/s with lidar, including in darkness.
- **Event cameras.** Each pixel reports changes on its own within microseconds, so there is no motion blur and they work in poor light. University of Zurich drones used them to dodge thrown balls.
- **Map matching.** As the drone flies, its own sensors see walls. Matching them to the radar map corrects both the drone's position and the map.
- **Smoke and dust** blind cameras and lidar. Small onboard radars work through them (MIT MiFly used 24 GHz radar).

### 8.8 Control and safety logic

- **Inner loop:** body rate control on the flight controller (PID control: correct in proportion to the error, its build-up over time, and how fast it is changing). Runs at thousands of times per second.
- **Outer loop:** trajectory tracking (MPC on the onboard computer).
- **Model the drag.** At speed, rotor drag pushes the drone off its path. Faessler and others showed that modelling it cut tracking error by about half.
- **Failsafes:** if the control link is lost, if the position estimate jumps, if the battery sags under a set voltage, or if the drone leaves its allowed volume, it must brake and land or hold. Decide each behaviour and test it with props off first.
- **Kill switch** on the pilot's transmitter, always.

### 8.9 Shell, payload and centre of gravity

- A full cage costs 3 times the drag of a streamlined body at 120 km/h (8.4). Options: front bumper only; a cage that is only added for the slow indoor part (two-stage idea); a cage designed as a smooth shell.
- The payload must hang at the centre of gravity, or the drone will need constant correction and lose thrust.
- Releasing 100 g suddenly changes the drone's weight by more than 10%. The controller must handle the jump; test it on a string first.
- Something soft and light (a water pouch) is safer for the person than something hard.

### 8.10 The real build process, step by step

What an engineering student actually goes through, in order.

1. **Numbers on paper.** Mass budget, drag, required TWR, current per motor, battery current, braking distances (8.4). Do this in a spreadsheet so every change updates everything.
2. **Simulation first.** Fly the design in a simulator before buying: ArduPilot SITL or PX4 with Gazebo for autonomy, Flightmare or the Agilicious simulator for agile flight. Try the mission of 8.2.
3. **Buy for one build plus spares.** You will break propellers every session and arms every few sessions. Buy at least 3 sets of props per flight day, 2 spare arms, 1 spare motor, 3 batteries.
4. **Tools.** Temperature-controlled soldering iron, good solder and flux, multimeter, a smoke stopper (a fuse that protects the board on first power-up), hex drivers, thread-lock, a LiPo charger with balance port, a fireproof battery box, safety glasses.
5. **Thrust stand tests.** Before building, test one motor with its propeller on a thrust stand: thrust, current, RPM and temperature at each throttle step. This gives the real TWR and the real current, which decides the ESC and battery. Many university labs have a stand; a simple one can be built with a load cell.
6. **Assembly details that matter:**
   - Wire gauge sized for current (main battery leads often 12 AWG).
   - Battery connector rated above peak current (XT60 or XT90).
   - Large capacitor on the power input to absorb voltage spikes.
   - Soft-mount the flight controller: vibration ruins the IMU's readings.
   - Thread-lock on every motor screw; check screws are not touching motor windings.
   - Correct motor rotation directions and propeller directions.
   - Strain relief on every wire; nothing that can reach a propeller.
   - Centre of gravity at the middle of the motors.
7. **First power-up:** smoke stopper on, props off. Check voltages, receiver binding, motor order and direction in the configurator.
8. **Configuration:** IMU calibration, receiver failsafe, arming switch, kill switch, RPM filtering via bidirectional DShot, blackbox logging on.
9. **First hover:** in a netted cage or open field, low height, with a spotter. Listen for oscillation; check motor temperature by touch after landing (warm is fine, too hot to hold is a problem).
10. **Tuning:** adjust PID gains and filters using blackbox logs. Most new builds need this.
11. **Speed ladder:** fly 5, 10, 15, 20, 25, 30, 33 m/s on a long straight in an open field, logging GPS speed, battery voltage, current and motor temperature. Stop if voltage sag or temperature grows faster than expected.
12. **Autonomy ladder:** hover on onboard estimation; follow a slow path outdoors; follow a path in a netted course built from cardboard walls; then speed it up step by step.
13. **Payload:** add weight in steps, then the release.
14. **Failure tests:** link loss, low battery, bad position estimate, one wall moved 30 cm from the map. Each must end safely.
15. **Write it all down** (section 20): photos, wiring diagram, settings files, logs, what broke.

### 8.11 Small details that cause big problems

- **Voltage sag:** at full throttle late in a flight, battery voltage drops and top speed falls. Plan for speed with a half-empty battery.
- **ESC desync:** a hard throttle punch can make a motor lose sync and stop; a drone at speed then flips. Test punches on the ground first and update ESC firmware.
- **Prop failure at speed:** cracked or nicked props can shatter. Replace any damaged prop.
- **UAE heat:** summer air near 45°C overheats motors, ESCs and batteries; LiPos degrade fast when stored hot. Fly in cooler hours and never leave batteries in a car.
- **Sand and dust** wear motor bearings; clean and check them.
- **Compass near steel** gives wrong headings; disable it indoors.
- **Ground effect and prop wash:** near the floor and in narrow corridors, the drone's own air bounces back and shakes it. Test in narrow spaces at low speed first.
- **Stairs:** air flows up and down stairwells; expect gusts.
- **Glass:** never plan a path through a closed window. Treat glass as wall; it may be invisible to some sensors.
- **Radio through walls:** the control and data links weaken inside; test the range through real walls.
- **Latency stack-up:** camera, processing, radio and motor delays add up. Measure the total, not each part.
- **Crashes are normal.** Expect many during tuning. Budget time and spares for them.

### 8.12 Test ladder with pass marks

| Step | Test | Pass mark |
|---|---|---|
| T1 | Thrust stand, one motor and prop | TWR with payload of at least 4 |
| T2 | Manual hover and tuning | Stable hover, no oscillation in logs |
| T3 | Speed ladder | 33 m/s reached and held for 2 s, motors under safe temperature |
| T4 | Braking test | Stops from 20 m/s within the predicted distance plus 20% |
| T5 | Autonomous slow path outdoors | Tracking error under 20 cm at 3 m/s |
| T6 | Netted course, preloaded path | Completes at 5 m/s with no contact |
| T7 | Netted course with one wall moved 30 cm | Detects and avoids, or stops safely |
| T8 | Full mission timing | Outside dash plus course under 10 s |

### 8.13 Rough budget

Prices are rough guesses; check current prices.

| Stage | What | Rough cost |
|---|---|---|
| Manual speed build | Frame, 4 motors, 4-in-1 ESC, flight controller, 3 batteries, charger, props, radio transmitter and receiver | about $400 to $600 |
| Spares for a month | Props, arms, one motor, one battery | about $100 to $150 |
| Autonomy | Onboard computer and carrier board, camera or depth sensor | about $400 to $900 |
| Extras | Lidar (optional), event camera (optional), gas test bench | $300 to $1,000+ |

Ask the university lab first: thrust stands, 3D printers, soldering stations and sometimes Jetson boards may already exist.

### 8.14 Research stages, from idea to proven vehicle

This is how a serious university lab would run the drone part: each stage answers one question, uses named tools, produces something you can show, and ends with a gate. You do not start the next stage until the gate is passed. The gates follow the design reviews used in aerospace (requirements review, preliminary design review, critical design review).

| Stage | Question it answers | Method and tools | Output | Gate |
|---|---|---|---|---|
| S0. Mission and requirements | What exactly must the vehicle do, in numbers? | Mission timeline (8.2); a requirements table where every line has a number and a way to test it | Requirements table, each line traceable to a test in 8.12 | Requirements review: no line without a number and a test |
| S1. Physics models and design search | Which size, rotor layout, cant angle and gas option is best on paper? | First-principles models: momentum theory for rotors, motor and battery models, drag; real propeller data from the UIUC propeller database; a script that sweeps thousands of designs. MIT's Computational Multicopter Design (Du and others, 2016) optimised the shape and the controller together; copy that idea. | A plot of the best trade-offs (top speed against sideways response against payload). The 14 research reports (section 21) feed this stage. | Preliminary design review: 2 or 3 designs chosen, with reasons |
| S2. Aerodynamics | How much drag and propeller interference does each shortlisted body really have? | Computational fluid dynamics (CFD): AirShaper (cloud), or free OpenFOAM or SU2. Then a real check: mount the body on a load cell on a car roof and drive at 30 to 100 km/h on a closed road, a cheap stand-in for a wind tunnel. | Drag area $C_D A$ for each design, checked against a real measurement | Simulated and measured drag agree within about 20% |
| S3. Propulsion | What thrust, response time and current do the real motors and props give, standing still and at speed? | Thrust stand with step tests (gives the motor time constant); thrust at forward airspeed from UIUC data or the car-roof rig; gas-jet bench test if used | Measured thrust, current and response curves | Measured TWR with payload of at least 4 |
| S4. Simulation and control design | Can the design fly the mission, including map errors? | Simulator with the measured models from S2 and S3; MPC or INDI controller; optionally a learned policy trained with random changes to the model (Swift's method); thousands of random runs with walls moved (D3) | Crash rate and mission time over many runs | Critical design review: design frozen, parts ordered |
| S5. Build and hardware-in-the-loop | Does the real electronics run the real software correctly? | Build per 8.10; the flight controller runs its real firmware while the simulator pretends to be the world | Working vehicle on the bench | All failsafes pass with props off |
| S6. System identification | How different is the real vehicle from the model? | Fly set manoeuvres, log everything, fit drag, inertia and motor models from the logs; update the simulator | Updated model, and the size of the "sim-to-real gap" | Simulated and real paths agree within the tracking target |
| S7. Flight envelope expansion | How fast, how hard, how sharp can it go safely? | Speed, braking and sideways ladders (8.12, T1 to T4), one step at a time | Measured envelope | Pass marks of 8.12 |
| S8. Mission integration | Can it fly a preloaded path through a course with map errors and link loss? | Netted course (section 21.14), paths from the planner, deliberate map errors, link cut mid-flight | Mission times, smallest gaps, crash rate | T5 to T8 pass |
| S9. Evidence | Would another lab believe the result? | Repeated runs with confidence intervals, open data and code, a written paper with the process logs | Paper draft and data | Review by a professor before submission |

**How realistic is AirShaper?** It is a cloud CFD service. Propellers are modelled with a "moving reference frame": the software spins the air around each propeller at the set RPM and computes thrust, power, torque and the swirling propwash over the body. Wingtra, a drone company, used it for 180 design simulations of a new drone over six months, and reported that it had first checked the software against a wind tunnel test of its older drone (these figures come from AirShaper's own video, so treat them as the vendor's claims). What it is good for here: drag of the body at 120 km/h, how the shell and arms disturb the propellers, comparing shell shapes in S2. What it does not give: the fast, changing flows of agile flight (thrust jumping in milliseconds, air bouncing off corridor walls, ground and wall effect). Those come from flight tests and system identification (S6). Check its current price and any student plan before relying on it; OpenFOAM and SU2 are free alternatives with a steeper learning curve.

**A detail that static thrust numbers hide.** A propeller pushes less when air is already flowing into it. At 120 km/h the drone is tilted 37° to 56° (8.4), so air enters each propeller at about 20 to 28 m/s. A 5-inch, 4.3-inch-pitch propeller at 30,000 RPM throws air at roughly 55 m/s, so the inflow takes a large bite out of its thrust. Thrust measured on a stand standing still overstates thrust at top speed. S3 must measure or look up thrust at forward speed (the UIUC database lists performance against the "advance ratio", forward speed divided by propeller tip travel).

### 8.15 Interference and link loss

A disaster site is full of radios: rescue teams, phones, other drones, and the trucks' own radar. Walls also cut the link (section 21.8). So the vehicle must finish its job without a link:

- The preloaded path is the main plan; the link only sends corrections.
- Onboard sensing keeps the position estimate going if outside fixes stop (8.7).
- Each failure has a planned action: lost link means continue the preloaded path and stop at a safe point near the person; lost position means brake and hover; low battery means land.
- The trucks' radar and the vehicle's radios use bands and timing that do not disturb each other.

Scope: this project designs for accidental interference and link loss. It does not design features to resist someone deliberately trying to stop or jam the vehicle, because a rescue vehicle has no need for them and they are what turn it into a weapon.


## 9. Part E: the glue

- **One shared coordinate system** for trucks, map, people and drone, matched to within centimetres. Anchor it with RTK GPS on the trucks and survey the building's outer corners.
- **Shared clocks** between trucks (5.6).
- **Data links.** Trucks to the planning computer: cables or a local Wi-Fi network. Planning computer to drone: a radio link that may weaken inside; the drone keeps the preloaded path as its backup plan.
- **Timing budget.** Scan, map, plan, launch, fly. Write down how many seconds each step may take, then measure it. Your call.
- **Handover.** The plan sent to the drone is a time-stamped trajectory plus the grid of nearby walls, so the drone can check its own sensors against the map.

## 10. Simulation plan on your PC

**Your machine:** RTX 5060 (8 GB GPU memory), 16 GB RAM, Ryzen 7 7800X3D, Ubuntu 26.04 under WSL2.

### Tool 1: gprMax (exact wave physics)

What it does: solves Maxwell's equations step by step on a grid of tiny cells (the FDTD method). Exact, slow. Made for ground-penetrating radar but works for any radio problem. Has a GPU solver.

Installed version: gprMax v4.0.2 (Caol Ila), in its own conda environment called `gprMax-v4` (Python 3.12). Install steps that worked on this PC:

```
# Miniconda (separate Python manager), once
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b -p ~/miniconda3
~/miniconda3/bin/conda init bash
source ~/.bashrc
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

# gprMax
git clone https://github.com/gprMax/gprMax.git ~/gprMax
cd ~/gprMax
conda env create -f conda_env.yml     # creates the environment gprMax-v4
conda activate gprMax-v4
python -m pip install -e .

# GPU support: the ready-built PyCUDA from conda-forge
conda install -y -c conda-forge pycuda
```

Two things that did not work, so you don't repeat them: `conda activate gprMax` (the environment is named `gprMax-v4`), and `pip install pycuda` (it tries to compile and fails on a missing `cudaProfiler.h`). The old `python setup.py build/install` steps are not used in v4.

Every time you start work:

```
conda activate gprMax-v4
cd ~/gprMax
python -m gprMax examples/gpr/basic/cylinder_Ascan_2D.in        # CPU
python -m gprMax examples/gpr/basic/cylinder_Ascan_2D.in -gpu   # GPU
```

The GPU takes about 3 seconds to start, so small 2D tests are faster on the CPU. Use `-gpu` for large models. Use `--geometry-only` to check a model's shape before running it.

**Size budget (corrected 10 December 2026).** Cells must be about one-tenth of the shortest wavelength in the model. Two things make that wavelength shorter than the first version of this file said. First, a Ricker pulse carries energy up to 2 to 3 times its centre frequency (gprMax docs, `docs/source/examples_simple_2D.rst`; gprMax v4's own resolution check tests 2.83 times the centre). Second, the wave is slowest inside the densest material, here concrete ($\varepsilon_r$ = 5.24), where the wavelength is $\sqrt{5.24}$ = 2.29 times shorter than in air. So the cell is $c / (3 f_c \sqrt{\varepsilon_r}) / 10$:

| Pulse centre | Cell (computed) | Used in E1 |
|---|---|---|
| 1 GHz | 4.4 mm | 4.37 mm |
| 2 GHz | 2.2 mm | 2.18 mm |
| 3 GHz | 1.5 mm | 1.46 mm |
| 5 GHz | 0.9 mm | 0.87 mm |

The old rule (wavelength in air at the centre frequency) gave 1 cm at 3 GHz, about 7 times too coarse per side.

- 2D slice, 3 m by 2.5 m at 1 mm: 7.5 million cells. Runs in tens of seconds on the RTX 5060 (E1 measured 34 to 80 s at 5 GHz).
- 3D room, 4 m by 4 m by 3 m at 1.5 mm: about 14 billion cells, not 48 million. Far too big for 8 GB. Even at 1 GHz (4.4 mm cells) it is about 0.6 billion cells, still too big.
- Whole building: Sionna RT only.
- Water-like people ($\varepsilon_r$ = 50) would need 0.7 mm cells at 6 GHz. E2 uses 1 mm cells and runs gprMax with `--allow-underresolved`; the inside of the body is then under-resolved, but the echo from its surface, which is what the radar sees, is not.

So gprMax is a 2D tool for this project, plus very small 3D pieces. The fallback in section 15 ("move E3 to E5 to gprMax on smaller scenes") only works in 2D.

### Tool 2: Sionna RT (fast ray tracing, whole building)

What it does: traces radio "rays" through a 3D scene, like game graphics trace light. Fast enough for a whole building and many truck positions. Differentiable: it can tell you how the signal would change if a wall moved slightly.

Installed version: Sionna RT 2.2.1 (with Mitsuba 3.9.1 and Dr.Jit 1.5.0), in a plain Python environment called `sounding-env` (Python 3.14). Install steps that worked:

```
sudo apt install -y python3-venv
python3 -m venv ~/sounding-env
source ~/sounding-env/bin/activate
pip install sionna-rt
```

It uses the GPU automatically. Check with `python -c "import sionna.rt, mitsuba as mi; print(mi.variant())"`; the answer should start with `cuda`.

**OptiX fix for WSL (needed, already done).** Sionna's ray tracing uses NVIDIA OptiX, which Windows does not pass into WSL. The first scene load failed with "Could not initialize OptiX". Fix used, without touching Windows:

1. Downloaded the Linux driver matching the WSL driver version (620.73.04) into the home folder: `wget https://download.nvidia.com/XFree86/Linux-x86_64/620.73.04/NVIDIA-Linux-x86_64-620.73.04.run`
2. Unpacked it without installing: `bash NVIDIA-Linux-x86_64-*.run -x --target driver`
3. Linked the CUDA library: `sudo ln -s /usr/lib/wsl/lib/libcuda.so /usr/lib/x86_64-linux-gnu/`
4. Copied the OptiX files into `~/driver-dist`: `libnvoptix.so.1`, `libnvidia-ptxjitcompiler.so.1`, `libnvidia-rtcore.so.*`, `libnvidia-gpucomp.so.*`, `nvoptix.bin`
5. Put the data file where the driver looks: `sudo mkdir -p /usr/share/nvidia && sudo cp ~/driver-dist/nvoptix.bin /usr/share/nvidia/`
6. Added two lines to the end of `~/sounding-env/bin/activate`, so they load every time:
   ```
   export DRJIT_LIBOPTIX_PATH=$HOME/driver-dist/libnvoptix.so.1
   export LD_LIBRARY_PATH=$HOME/driver-dist:/usr/lib/wsl/lib:$LD_LIBRARY_PATH
   ```

Mitsuba's guide describes a different version of this fix (copying the files into `C:\Windows\System32\lxss\lib` from Windows Explorer). That was not needed. Both are unofficial. If you update the Windows NVIDIA driver, `nvidia-smi` will show a new version number, and steps 1 to 5 must be redone with the matching Linux driver. GPU speed under WSL is a bit lower than on native Linux, so treat timings as slightly pessimistic.

Every time you start work:

```
source ~/sounding-env/bin/activate
```

Check before relying on it: which interactions your version models (reflection, diffraction, scattering, and especially transmission through walls). The Sionna RT technical report lists them.

### Experiment ladder: building and people

Log every experiment (section 20).

- **E0. Smoke test.** Done 10 December (section 20).
- **E1. One wall (gprMax, 2D).** A 20 cm concrete wall (use the ITU values from 5.2) and a metal target 2 m behind it. Sweep the centre frequency from 1 to 5 GHz. Questions for you: at what frequency does the target disappear? Does the target appear shifted by the amount predicted in 5.3?
- **E2. One room plus a breathing person (gprMax, 2D).** Model the person as a water-like shape (permittivity about 50) that moves 5 mm back and forth at 0.25 Hz. Question: can you see the breathing after subtracting the still background (section 6)? Also compare CPU and GPU run time on this larger model.
- **E3. Fake building (Sionna RT, 3D).** Two floors, a few rooms, doors, stairs, ITU materials. Antennas on four sides along driving paths.
- **E4. Rebuild and score.** Back-projection with and without wall compensation (5.3, 5.7), then walls, then the cube grid. Score against the true building (section 11).
- **E5. Fit the building (Sionna RT).** Start from E4's answer, compare simulated and "measured" signals, nudge walls until they match (5.10, option 6). Compare against E4.
- **E6. Path.** Inflate, run A*, fit a trajectory (section 7). Check against the true building.
- **E7. Sides test.** Repeat E4 with 1, 2, 3 and 4 sides. How much does each side add?
- **E8. Clock error test.** Add random clock errors to each truck (5.6). How much error can the map survive, coherent and incoherent?
- **E9. Shadow plus echo.** Add shadow-mode data (5.8) into the occupancy grid (5.9). Does it reduce missed walls?

### Experiment ladder: drone

- **D0. Paper numbers.** Spreadsheet of section 8.4 for your chosen parts. Mission time by the method of 8.2.
- **D1. Simulator flight.** Write a small Python 6-DoF model and connect it to ArduPilot SITL (21.13; Isaac Sim, Aerial Gym and Flightmare do not fit this PC). Fly a model with your mass and TWR along a straight 60 m dash and brake. Compare with D0.
- **D2. Indoor course.** Fly the trajectory from E6 through the fake building in the simulator. Record time and smallest wall gap.
- **D3. Sideways response.** Same course, but move one wall 30 cm from where the map says. Compare three versions: tilt only, small canted rotors, gas kicks with 1 ms response. Count crashes over many random runs. This decides whether version 2 of the drone needs canted rotors or gas.

## 11. How to score

**Map**
- Wall position error: average distance (cm) between rebuilt and true walls.
- Grid overlap (IoU): of all cubes marked wall in either map, the share marked wall in both. 1.0 is perfect.
- Missed wall rate and ghost rate (5.1 targets).

**People**
- Found, missed and false alarms; position error in cm; breathing rate error.

**Path**
- Does the path cross a true wall? Smallest gap to a true wall.

**Drone**
- Mission time; smallest gap to any wall; tracking error; crash rate over many simulated runs with map errors.

**System**
- Time from scan start to path ready.

## 12. Hardware phases and rough costs

Prices are rough estimates; check before buying.

- **Phase 0, $0.** Everything in section 10.
- **Phase 1, about $50.** Four or more ESP32 boards (about $8 each) reading Wi-Fi channel details (CSI) around one room. Detect walking, then breathing. One study found a single well-placed link beat a 72-link mesh, so placement matters more than count. A homemade directional antenna reached 92% activity recognition through a wall.
- **Phase 2, around $200 to $350.** A low-cost software radio (SDR) running stepped-frequency radar. Check its sweep speed against 5.5 before buying (thousands of frequency steps per second). A 2025 paper did this and detected a still person behind a wall. Point it at one wall. Can you see the wall behind it, and its corner?
- **Phase 3, about $500 to $750.** The manual speed drone from 8.6 and 8.13, plus spares.
- **Phase 4, about $400 to $900.** Autonomy: onboard computer and sensors.
- **Phase 5, small cost, needs lab safety approval.** Gas-jet test bench: CO₂ cartridge, regulator, fast solenoid valve, nozzle, load cell. Measure push and response time on the bench before any flight. Only if D3 says it is worth it.

## 13. Rules, safety and ethics

- **Radio rules.** In the US, through-wall imaging devices are limited to police, fire and rescue, operating between 1.99 and 10.6 GHz under FCC rule 15.510, with strict power limits. In the UAE, wide-band devices fall under TDRA's UWB and short-range device rules. Keep power low, test only on your own walls, and check with TDRA before real tests.
- **Drone rules.** Normally both user and drone must be registered with the GCAA, with a training certificate from an accredited centre; daylight only, within sight, never over populated areas (a busy campus green counts). On 28 February 2026 the GCAA suspended all drone permits; the April update (Safety Decision 2026-03, Issue 03) still suspended drones except specialised operations. Air traffic returned to normal in May 2026, but whether hobby flying reopened was not confirmed. Check the UAE Drone app or the GCAA, and get university permission, before any outdoor flight. Start indoors, in a netted cage.
- **Fast drones hurt people.** A 0.9 kg drone at 33 m/s carries about 500 joules, more than a thrown brick. Fly speed tests only in a closed, empty area, with a spotter and a kill switch. Remove props for every bench test.
- **LiPo batteries can burn.** Charge at 1C on a non-flammable surface, never unattended; store at 3.80 to 3.85 V per cell in a metal box; land at about 3.5 V per cell under load; retire any swollen or damaged pack and take it to battery recycling.
- **Building a drone may itself need a licence.** UAE Federal Decree-Law 26/2022 covers design and manufacture, not only flight. Get written answers from ADU and the GCAA before buying parts (21.12).
- **Pressure.** Gas cartridges, regulators and launchers need lab safety approval and supervision.
- **Dual use.** The same system could plan raids. Keep the project and any pitch focused on search and rescue.
- **Ownership.** Before sharing details with any company, talk to the university's research or technology-transfer office.

## 14. Open research questions (yours to think through)

- How do you join shadow-mode and echo-mode data into one grid? Which one do you trust where? (5.9)
- Can wall compensation be done layer by layer through a whole building, and how fast do the errors grow with each wall? (5.3)
- Can people's movement tracks be used as evidence of doors and stairs inside the map-fitting step?
- What is the smallest number of truck positions that still gives a safe path? Is there a rule linking building size to needed positions?
- How should "unknown" cubes be handled so the drone stays safe without refusing every path?
- Can the trucks' radar track the drone well enough to replace onboard position sensors?
- Is 1 ms sideways response (gas) worth its weight compared to 100 ms (tilting) when the map has 30 cm errors? (D3)
- Which cant angle gives the best trade between top speed and sideways response for this mission? (8.5)
- When the path is blocked mid-flight, what should the drone do in the next half second?
- Which other fields solve the same "see inside without opening" problem (medical CT, seismic imaging of the earth, archaeology with ground radar)? What method from them has not been tried on buildings?

## 15. Risks and stop points

- If E1 shows walls of your chosen material block too much signal at useful bandwidths, change frequency or material assumptions before going further.
- If E7 shows four sides still leave the middle mostly unknown, the project's claim shrinks to "buildings up to size X". That is still a result; write it down.
- If Sionna RT cannot model transmission through walls well enough, E3 to E5 move to gprMax on smaller scenes, or to a different simulator.
- If the GPU cannot run something, try the CPU or a smaller scene before assuming it is impossible.
- If D2 shows doorways cannot be passed with the inflation of section 7, either the drone must be smaller or the map better; decide which before buying parts.
- If drone flying stays suspended in the UAE, keep the drone part in simulation and on the bench, and push the mapping part to a paper first.

## 16. Schedule

Free full-time from 10 December until the end of the year. A step here is a work session, not a computer run; the simulations take seconds to minutes. The slow part is your own thinking: designing the fake building, choosing how to turn echoes into walls, and writing the scoring code.

- Done, 10 December: tools installed, E0 (section 20).
- Next: E1 and E2. Small, can be done in one sitting.
- In parallel: D0 (drone numbers on paper). Needs no simulator.
- Then: build the fake building (E3). Decide cube size and truck paths first, and write both in the decision log.
- Then: E4 and the scoring code from section 11. This is the first real mapping result.
- Then: E6 and D1 to D2: the first full simulated mission.
- Then: D3, E5, E7 to E9, depending on what the results show.
- Before 31 December: write up what you learned, with the logs, pictures and scores, as the start of the paper's methods section. Decide which drone parts to buy, if any, from D3.

## 17. Decision log

| Date | Decision | Why | Evidence |
|---|---|---|---|
| 10 Dec 2026 | Simulators: gprMax v4.0.2 and Sionna RT 2.2.1 | Exact wave physics for small scenes, fast ray tracing for whole buildings | Both run on the RTX 5060 (section 20) |
| 10 Dec 2026 | Small tests run on CPU, large ones on GPU | GPU start-up costs about 3 s | E0 timings (section 20) |
| 10 Dec 2026 | Drone top speed target 120 km/h | Cross the open ground in 2 to 3 s | Abdulrahman's requirement; Agilicious reached 131 km/h |
| 10 Dec 2026 | Project name: Clew | Ariadne's thread through the labyrinth, the same job as the preloaded path | Chosen by Abdulrahman from Clew, Ariadne, Pharos |
| | Cube size | | E4: scored at 20 cm. The image repeats a dot pattern every 1 m (the transmitter spacing), so the cube size is not the limit yet (section 20) |
| | Frequency band | | E1: at 1 to 3 GHz the target echo is 31 to 50 dB under the wall echo and the modelled margin covers 2 to 5 concrete walls; at 4 to 5 GHz it is 59 to 66 dB under (section 20) |
| | Coherent or incoherent fusion across trucks | | E8: adding each truck's image by power beats one shared-phase image at every clock error tried, including 0 ps; E10: each truck imaged on its own clock, interior kept where opposite trucks agree, gives 2.4% ghosts on the first floor. So the evidence points to no shared clock between trucks (section 20) |
| | Truck layout with two trucks (A opposite, B adjacent, C drive round) | | E10, noise-free: missed / ghosts on ground and first floor: A 52% / 0% and 41% / 3.4%; B 62% / 0% and 58% / 43%; C 23% / 0% and 7.9% / 2.4%. The Villanova lab test favours adjacent sides (section 20, design_draft.md) |
| | Wall imaging method | | E10: walls as mirrors, 9.8 times faster than back-projection (measured) and 21.7 cm / 65% / 34% down to 0.5 cm / 23% / 0% on the ground floor, four sides (simulated, section 20) |
| | How to treat unknown cubes | | E6: a map with the inner walls missing put the planned path through 3 true inner walls (section 20) |
| | Drone version 2 sideways method (canted, gas, none) | | D3: with doors taken at 5 m/s, canted rotors touched a wall in 10% of 300 runs, tilt only in 20%, gas in 22%; provisional (section 20) |

## 18. Glossary

**A\* search.** A way to find the shortest path on a grid. It tries the most promising directions first, so it is fast.

**Aliasing (grating lobes).** False copies of objects in an image, caused by measuring at points that are too far apart.

**Back-projection.** A standard way to make a radar image: for every point in space, add up all the echoes that could have come from it. Real objects add up strongly; empty space does not.

**Bandwidth.** How wide a range of frequencies a signal covers. More bandwidth means sharper depth.

**Bidirectional DShot.** A digital protocol between flight controller and motor controllers that also reports each motor's speed back, used for filtering vibration.

**Blackbox.** The flight controller's log of sensor readings and commands, used for tuning and finding faults.

**C rating.** How much current a LiPo battery can deliver: capacity in amp-hours times C rating gives the maximum current in amps.

**Cant angle.** The fixed angle by which a rotor is tilted away from vertical.

**Centre of gravity (CG).** The balance point of the drone. It should sit at the centre of the motors.

**Clutter removal.** Subtracting the still part of the signal so that only things that moved remain.

**Conductivity ($\sigma$).** How much a material absorbs the wave's energy, in siemens per metre.

**CSI (channel state information).** Detailed measurements a Wi-Fi chip makes of how the signal arrived, for each small frequency piece. Changes when people move or breathe.

**dB (decibel).** A scale for strength ratios. Every 10 dB is 10 times; 30 dB is 1,000 times. dBm is power compared to 1 milliwatt; dBi is antenna gain compared to an antenna that sends equally in all directions.

**Differentiable simulator.** A simulator that can also tell you how its output would change if you changed an input slightly (like moving a wall). This lets a computer adjust a guessed building step by step until it matches the measurements.

**Doppler effect.** A moving object shifts the frequency of the echo. Used to spot motion.

**Drag area ($C_D A$).** Drag coefficient times frontal area; how much air resistance a shape has.

**EIRP.** The power an antenna sends in its strongest direction, counting its gain. Radio rules usually limit EIRP.

**ESC (electronic speed controller).** The board that drives each brushless motor.

**Event camera.** A camera whose pixels each report brightness changes on their own, within microseconds, with no frames and no motion blur.

**FDTD (finite-difference time-domain).** A way to simulate radio waves by splitting space into tiny cells and stepping time forward. Exact but costly. gprMax uses it.

**GPS-disciplined oscillator.** A very stable clock kept on time by GPS, so radios in different places agree on the time.

**IMU.** The motion sensor in a drone (accelerometers and gyroscopes). Fast, but its position estimate drifts.

**KV.** A motor's speed per volt with no load. KV times battery voltage is the motor's top speed in RPM before the propeller loads it.

**Lidar.** A laser scanner that measures distance to surfaces.

**Link budget.** Adding up all gains and losses from sender to receiver to see if the signal is strong enough.

**Log-odds.** A way to store a probability that makes combining evidence a simple addition.

**Minimum-snap trajectory.** A smooth flight path that keeps changes in acceleration small, easy for a drone to follow.

**MPC (model predictive control).** A controller that predicts the next fraction of a second using a model of the drone and picks the best commands.

**Multistatic radar.** Senders and receivers in different places; each receiver can hear every sender.

**Occupancy grid.** A grid where each cell stores how likely it is to be solid.

**Optical flow.** A downward camera watching the ground slide by, which gives speed over the ground.

**Permittivity ($\varepsilon_r$).** How much a material slows radio waves; the wave moves at $c/\sqrt{\varepsilon_r}$ inside it.

**PID control.** Correcting by an amount proportional to the error, to its build-up over time, and to how fast it is changing.

**Radar cross section.** How large an object looks to a radar, in square metres.

**Ray tracing.** Simulating waves as straight rays that bounce and bend. Fast, less exact than FDTD.

**Regularisation (Tikhonov).** Choosing the smoothest answer when many answers fit the data.

**RSSI.** Received signal strength: how strong a signal arrived, one number.

**RTK GPS.** GPS corrected by a nearby base station, accurate to about a centimetre.

**SAR (synthetic aperture radar).** Moving a radar and combining its echoes so it acts like one very long antenna. Gives a sharp image.

**SDR (software-defined radio).** A radio whose signal processing is done in software, so it can be programmed to act as different kinds of radio, including radar.

**Snell's law.** The rule for how much a wave bends when it enters a different material.

**Specific impulse ($I_{sp}$).** How efficiently a rocket or gas jet uses its fuel, in seconds. Higher is better.

**Stepped frequency.** Sending one frequency at a time across a range and combining them, so a narrow radio acts like a wide-band one. Slower, cheaper, and much less noise per step.

**Thrust-to-weight ratio (TWR).** Maximum thrust divided by weight. Decides how hard a drone can speed up, brake and turn.

**Time-optimal trajectory.** The fastest possible path a drone can fly using all its thrust.

**UWB (ultra-wideband).** Signals that cover a very wide band (usually 500 MHz or more). Good for sharp depth. Regulated.

**VIO (visual-inertial odometry).** Estimating position by combining a camera with the motion sensor.

**Voxel.** One small cube in a 3D grid.

**Wall compensation.** Correcting radar delays for the slower speed and bending of waves inside walls.

**White Rabbit.** A system that sends very exact time over fiber cable.

## 19. Reading list

Building mapping from outside
- DARPA, Through Wall Imaging: Historical Perspective and Future Directions: https://apps.dtic.mil/sti/pdfs/ADA504558.pdf
- LLNL patent US8207886 (model-based building layout): https://patentimages.storage.googleapis.com/97/78/f5/e81225b9ea1a4a/US8207886.pdf
- US Army Research Lab, Three-dimensional Radar Imaging of a Building: https://apps.dtic.mil/sti/pdfs/ADA571740.pdf
- DRDC, 3-D through-wall SAR: https://apps.dtic.mil/sti/pdfs/AD1003613.pdf
- DRDC, stationary human detector in 3-D through-wall radar images: https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/STO-MP-SET-247/$MP-SET-247-KN1.pdf
- Cranfield, Multistatic dual-polarimetric through-wall 3D SAR: https://dspace.lib.cranfield.ac.uk/bitstream/1826/16860/1/Multistatic_dual-polarimetric_through-wall_3D-SAR-2021.pdf
- MIT Lincoln Lab, Through-Wall Imaging Radar: https://www.ll.mit.edu/media/6271
- Amin (ed.), Through-the-Wall Radar Imaging, CRC Press, 2011: https://www.routledge.com/product/isbn/9781439814765
- Building layout from radar image, MST method (2014): https://asp-eurasipjournals.springeropen.com/articles/10.1186/1687-6180-2014-31
- Sparse building layout with construction rules: https://orbilu.uni.lu/bitstream/10993/25000/1/DEFINITIU.pdf
- CWSNet (2026): https://pure.bit.edu.cn/en/publications/cwsnet-a-building-layout-sensing-network-with-corner-and-wall-inf/
- ThruMapper, UCL: https://discovery-pp.ucl.ac.uk/id/eprint/1534611/1/Chetty_hotmobile17-paper21.pdf
- Elfes, Using occupancy grids for mobile robot perception and navigation (1989): https://faculty.iiit.ac.in/~mkrishna/ElfesOccupancyGrids.pdf

Materials and walls
- ITU-R P.2040, building material effects on radio propagation: https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2040-3-202308-I!!PDF-E.pdf
- MathWorks summary of the ITU-R P.2040 table: https://www.mathworks.com/help/comm/ref/buildingmaterialpermittivity.html
- Wi-Fi loss through building materials: https://blog.ibwave.com/tag/3d-modeling/page/2/?amp=1
- Aalborg, modern building penetration 800 MHz to 18 GHz: https://vbn.aau.dk/ws/files/204386691/modern_attenuation_IEEE.pdf

Wi-Fi and low-cost sensing
- Mostofi lab, 3D through-wall imaging with Wi-Fi and drones: https://web.ece.ucsb.edu/~ymostofi/3DThroughWallImaging.html
- Depatla, Buckland, Mostofi, X-Ray Vision with Only WiFi Power Measurements: https://web.ece.ucsb.edu/~ymostofi/papers/TVT15_DepatlaBucklandMostofi.pdf
- Mostofi lab Wi-Fi imaging dataset: https://web.ece.ucsb.edu/mostofi-lab/code-data/WiFiImagingData2014
- Wilson and Patwari, Radio Tomographic Imaging: https://span.ece.utah.edu/uploads/RTI.pdf
- Wilson and Patwari, through-wall tracking (VRTI): https://arxiv.org/abs/0909.5417
- MIT Wi-Vi: https://people.csail.mit.edu/fadel/wivi/design.html
- MIT RF-Capture: https://people.csail.mit.edu/hongzi/content/publications/RFcapture-TOG.pdf
- Low-cost SDR stepped-frequency through-wall radar (2025): https://mdpi.com/2079-9292/14/3/527
- ESP32 directional antennas for through-wall sensing: https://arxiv.org/pdf/2401.01388
- ESP32 mesh link placement study: https://arxiv.org/pdf/2602.10823v3
- wifi-ghost (ESP32 breathing detection project): https://github.com/heyfinal/wifi-ghost

People, breathing, victims
- MIT Lincoln Lab MURMUR: https://www.ll.mit.edu/doc/motion-under-rubble-measured-using-radar-murmur
- Humans vs animals by vital signs (IR-UWB): https://pmc.ncbi.nlm.nih.gov/articles/PMC6888617
- IR-UWB through-wall human motion dataset: https://arxiv.org/pdf/2008.13598v1.pdf
- EU MOBNET phone-finding drone: https://cordis.europa.eu/project/rcn/199300/brief/en
- Lifeseeker (MathWorks story): https://uk.mathworks.com/company/mathworks-stories/signal-processing-turns-cell-phones-into-search-and-rescue-beacons.html
- SARDO (IEEE Spectrum): https://spectrum.ieee.org/tech-talk/robotics/drones/searchandrescue-drone-locates-victims-by-homing-in-on-their-phones
- Aalborg, GSM localization in disasters: https://projekter.aau.dk/projekter/files/213387349/master.pdf
- Gas sensors to locate disaster victims (review): https://link.springer.com/article/10.1007/s11069-024-06809-5

Fast and agile drones
- Agilicious, open-source agile quadrotor: https://arxiv.org/abs/2307.06100 and https://agilicious.readthedocs.io/
- Swift, champion-level drone racing (Nature 2023): https://pmc.ncbi.nlm.nih.gov/articles/10468397
- SUPER, safety-assured high-speed navigation (Science Robotics 2025): https://github.com/hku-mars/SUPER and https://lead.hku.hk/en/article/2025/05/hku-engineering-team-revolutionises-drone-technology-with-bird-like-autonomous-flight-for-micro-air-vehicles
- Foehn et al., Time-optimal planning for quadrotor waypoint flight: https://arxiv.org/abs/2108.04537v3
- Mellinger and Kumar, Minimum snap trajectory generation: https://ieeexplore.ieee.org/abstract/document/5980409
- Faessler et al., rotor drag in high-speed tracking: https://arxiv.org/pdf/1712.02402
- Event cameras for dodging obstacles (IEEE Spectrum): https://spectrum.ieee.org/amp/event-camera-helps-drone-dodge-thrown-objects-2650278507
- Learning High-Speed Flight in the Wild: https://arxiv.org/pdf/2110.05113
- High-speed navigation in unknown environments: https://arxiv.org/html/1806.07053
- LOONG time-optimal indoor flight: https://arxiv.org/pdf/2601.07434
- Real-world FPV top speeds by build class: https://www.unmannedtechshop.co.uk/blogs/knowledge-base/fpv-drone-top-speed-how-fast-real-world-by-build-class
- How to make an FPV drone faster: https://oscarliang.com/faster-fpv-drone/

Sideways force and odd shapes
- ETH Omnicopter (IEEE Spectrum): https://spectrum.ieee.org/eth-zurich-omnicopter-plays-fetch
- Rajappa et al., tilted hexarotor: https://hal.archives-ouvertes.fr/hal-01134829
- Rashad et al., fully-actuated hexarotor: https://arxiv.org/abs/1709.05398
- VoliroX: https://arxiv.org/pdf/1810.06258
- FAST-Hex: https://arxiv.org/abs/2004.06612v1
- Dual-frame passively tilting hexacopter (thrust cancellation problem): https://arxiv.org/html/2511.15225v1
- Keipour et al., fully-actuated multirotors with standard flight stacks: https://arxiv.org/pdf/2011.06666v2.pdf
- ArduPilot 6DoF attitude control source: https://cocalc.com/github/Ardupilot/ardupilot/blob/master/libraries/AC_AttitudeControl/AC_AttitudeControl_Multi_6DoF.h
- MIT insect robot (2025): https://news.mit.edu/2025/mit-engineers-design-aerial-microrobot-fly-like-bumblebee-1203
- MIT TALARIS hopper (fans plus cold gas): https://dspace.mit.edu/handle/1721.1/67069
- Prox-1 3D-printed cold gas thruster (fast valves, measured Isp): https://core.ac.uk/download/211332927.pdf
- Micro-thruster comparison table: https://pdf.arxiv.org/pdf/1812.11662
- Cold gas thruster basics: https://www.Wikipedia.org/wiki/Cold_gas_thruster

Drone navigation and protection
- MIT MiFly: https://par.nsf.gov//servlets/purl/10599665
- MIT MiNav: https://dspace.mit.edu/handle/1721.1/164276
- Flyability Elios: https://www.popsci.com/new-drone-can-assist-rescue-workers/

Building and testing a drone
- MIT Computational Multicopter Design (Du and others, 2016): https://copter.csail.mit.edu/
- UIUC propeller database: https://m-selig.ae.illinois.edu/props/propDB.html
- Wingtra and AirShaper, 180 simulations (DroneXL): https://dronexl.co/2026/10/10/wingtraray-180-simulations-airshaper-design/
- Thrust stand testing of motors and props: https://www.tytorobotics.com/blogs/articles/how-to-test-brushless-motors-and-propellers
- LiPo battery guide (voltages, C rating, safety): https://oscarliang.com/lipo-battery-guide
- Thrust-to-weight ratio, how to calculate: https://www.unmannedtechshop.co.uk/blogs/knowledge-base/fpv-drone-thrust-to-weight-ratio-how-to-calculate-twr

Timing and sync
- UCL, multistatic radar sync with off-the-shelf GPSDOs: https://discovery.ucl.ac.uk/10160187/1/Multistatic%20Radar%20Synchronisation%20Using%20COTS%20GPS%20Disciplined%20Oscillators.pdf
- Cape Town, White Rabbit for multistatic radar: https://open.uct.ac.za/items/2ade182a-f162-41ba-a1d0-43033bcadc2a

Simulators
- gprMax: https://github.com/gprmax/gprMax
- gprMax GPU guide: https://gprmax.readthedocs.io/en/latest/gpu.html
- Sionna installation: https://nvlabs.github.io/sionna/installation.html
- Sionna RT technical report: https://arxiv.org/html/2504.21719v2
- Sionna setup on WSL2 with an RTX 5060: https://kim-junseok.github.io/posts/sionna-setup-guide/
- Mitsuba OptiX setup for WSL: https://github.com/mitsuba-renderer/mitsuba3/blob/master/docs/src/optix_setup.rst

Rules
- FCC 47 CFR 15.510: https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15/subpart-F/section-15.510
- UAE TDRA UWB and SRD regulations v4.0: https://ib-lenhardt.de/assets/pdf/archive/UWB_and_SRD_Regs_V4.0.pdf
- GCAA UAS registration: https://gcaa.gov.ae/en/pages/uasregistration.aspx
- GCAA Safety Decision 2026-03, Issue 03: https://www.gcaa.gov.ae/en/epublication/EPublications/Safety%20Decisions/2026/2035-SAFETY%20DECISION%202026-03%20-%20TEMPORARY%20SUSPENSION%20OF%20UNMANNED%20AIRCRAFT%20SYSTEMS%20DRONES%20LIGHT%20SPORT%20AIRCRAFT%20AND%20BALLOON%20-%20ISSUE%2003.pdf

Products and industry
- Camero Xaver LR80 datasheet: https://equipnor.com/media/3327/camero-xave-long-range-en.pdf
- EDGE at Marrakech Air Show 2026 (search-and-rescue cellular system, seven business groups): https://www.zawya.com/en/press-release/events-conferences/edge-returns-to-marrakech-air-show-2026-with-sensing-counter-drone-and-precision-capability-1532108

## 20. Progress log

### 10 December 2026: setup and E0

**The PC.** AMD Ryzen 7 7800X3D (8 cores, 16 threads), 16 GB RAM, 1 TB disk, NVIDIA RTX 5060 with 8 GB memory. Ubuntu 26.04.1 under WSL2 on Windows, reached over SSH. Windows NVIDIA driver 621.40; WSL driver 620.73.04; supports CUDA 13.5.

**Steps, in order**

1. Checked the hardware with `inxi -Fza`. It does not show the graphics card inside WSL, which is normal.
2. `nvidia-smi` was "not found". It lives at `/usr/lib/wsl/lib/nvidia-smi`, supplied by the Windows driver. Ran it from there: RTX 5060 seen, 8,151 MB total, 844 MB in use at idle. Added `/usr/lib/wsl/lib` to the PATH in `~/.bashrc`. Did not install any Linux NVIDIA driver inside Ubuntu, because that can break GPU access in WSL.
3. Made `sounding-env` and installed Sionna RT 2.2.1. It picked the GPU (`cuda_ad_mono_polarized`).
4. First Sionna run failed: OptiX could not be loaded. Fixed as described in section 10 (Tool 2), without walking to the PC.
5. Installed Miniconda (conda 26.10.0) and gprMax v4.0.2. The guide's environment name and build steps were out of date; the working steps are in section 10 (Tool 1).
6. GPU support for gprMax: `pip install pycuda` failed while compiling; the conda-forge build worked.

**E0 results**

| Tool | Test | Where it ran | Time | Memory |
|---|---|---|---|---|
| Sionna RT 2.2.1 | Built-in street canyon scene, 1 sender, 1 receiver, paths up to 3 bounces | GPU (OptiX) | 0.66 s first run (includes one-time compiling), 0.03 s second run | not measured yet |
| gprMax v4.0.2 | `cylinder_Ascan_2D` (radar pulse on a metal cylinder in soil, 12,600 cells, 637 time steps) | CPU, 8 threads | 0.11 s total (0.065 s solving) | about 163 MB |
| gprMax v4.0.2 | Same model | GPU (CUDA) | 3.41 s total (0.11 s solving) | about 202 MB on the PC, about 1.2 GB on the GPU |

**What this means**

- Both tools work on the GPU, so the full simulation plan (E1 to E7) can run on this PC.
- For tiny models the GPU is slower overall because of start-up time. It should win on large 3D models; check this in E2.
- gprMax reserves about 1.2 GB of GPU memory even for a tiny model, so the usable budget for big models is less than the full 8 GB.

**Files on the PC**

- `~/e0_sionna.py`: the Sionna E0 test script.
- `~/gprMax/examples/gpr/basic/cylinder_Ascan_2D.h5`: the gprMax E0 output.
- `~/driver-dist/`: OptiX files for the WSL fix. Do not delete.
- `~/NVIDIA-Linux-x86_64-620.73.04.run` and `~/driver/`: the unpacked Linux driver. Safe to delete once everything works; keep them if you may redo the fix.

**Still open from E0**

- GPU memory for the Sionna run (run `nvidia-smi` in a second window while it runs).
- Plot the gprMax result to see the echo: `python -m toolboxes.Plotting.plot_Ascan examples/gpr/basic/cylinder_Ascan_2D.h5` (check the exact plotting command in the v4 docs; the folder may differ).

**Next:** E1, one concrete wall with a metal target behind it, sweeping frequency from 1 to 5 GHz.

### 10 December 2026, evening: simulation sprint (E1 to E9, D0 to D3)

Run by Claude over SSH on the lab desktop (RTX 5060, 8 GB), in one five-hour session. All scripts are in `sim/` (copied to `~/clew/sim/` on the desktop), all small outputs in `results/`. Large data (about 1.5 GB of channel responses) stays in `~/clew/e3/` on the desktop. Every number below is **simulated** unless marked otherwise. Gate checks for every experiment are in `GATES.md` and `tools/verify.py`.

**Setup notes that cost time, so you don't repeat them**

- gprMax must be run from `~/clew` (or any folder except home). From home, the `~/gprMax` repository folder hides the installed package and `python -m gprMax` fails with "module 'gprMax' has no attribute 'cli'".
- gprMax on the GPU must run inside the activated environment: `conda run -n gprMax-v4 python -m gprMax model.in -gpu`. Calling the environment's Python directly finds no `nvcc`, and the system gcc 15 is refused by nvcc ("gcc versions later than 14 are not supported"). The environment brings its own gcc.
- Sionna RT on this PC: transmitters in batches of 8. All 64 transmitters at once filled 7.6 of 8 GB of GPU memory and stalled for over 5 minutes. 10⁵ rays per transmitter gave the same channel as 10⁶ to 0.1%.

**E1. One wall, 1 to 5 GHz (gprMax 2D)** (`sim/e1_wall.py`, `results/e1/`)

- Setup: 20 cm concrete ($\varepsilon_r$ = 5.24, $\sigma$ from the ITU formula at each centre frequency), metal cylinder (5 cm radius, 2D so infinitely long) 2 m behind the wall, antenna 0.5 m in front. Ricker pulse at 1, 2, 3, 4, 5 GHz. Cell size from the corrected rule in section 10 (4.37 mm down to 0.87 mm). Three models per frequency: wall only, wall plus target, target only. Wall-plus-target minus wall-only leaves the target echo alone.
- Run time on the RTX 5060: 2.3 s per model at 1 GHz, 34 to 80 s at 5 GHz (15 models in about 4.5 minutes).
- Results (`results/e1/summary.json`, pictures `e1_traces.png`, `e1_summary.png`):

| Centre | Target shift, measured | Two-way wall loss, measured | Same, plan 5.2 formula | Target below the wall echo | Link margin, one wall (modelled) |
|---|---|---|---|---|---|
| 1 GHz | 26.2 cm | 15.9 dB | 16.1 dB | 31 dB | +67 dB |
| 2 GHz | 26.3 cm | 25.5 dB | 25.6 dB | 41 dB | +51 dB |
| 3 GHz | 26.1 cm | 34.0 dB | 34.1 dB | 50 dB | +39 dB |
| 4 GHz | 26.2 cm | 42.2 dB | 42.0 dB | 59 dB | +28 dB |
| 5 GHz | 26.1 cm | 49.7 dB | 49.4 dB | 66 dB | +19 dB |

- Predicted shift from 5.3: $d(\sqrt{\varepsilon_r} - 1)$ = 25.8 cm. Measured 26.1 to 26.3 cm at every frequency, so the shift does not depend on frequency, as the formula says. The 0.3 to 0.5 cm excess is about one cell at 1 GHz and is within the pulse-timing accuracy.
- The plan 5.2 loss formula matches the full-wave result to within 0.3 dB at all five frequencies. You can trust that table.
- "At what frequency does the target disappear?" In a noise-free simulation it stays visible at all five frequencies tested. With the 5.4 budget (narrow filter, 400 steps, 100 positions, legal power: +51 dB margin at 2 GHz, then subtracting the extra measured wall loss and the $\lambda^2$ term; **modelled**), one 20 cm concrete wall leaves a margin at every frequency up to 5 GHz. The number of such walls before the margin runs out is about 5 at 1 GHz, 3 at 2 GHz, 2 at 3 GHz and 1.4 at 5 GHz. So the answer is "it depends on how many walls": behind two concrete walls the target is gone above about 3 GHz.
- The bigger practical number is the dynamic range: the target echo is 31 dB (1 GHz) to 66 dB (5 GHz) weaker than the wall's own echo, in the same receiver. A cheap SDR with about 60 dB of usable dynamic range cannot see the target above about 4 GHz even with no noise. This favours 1 to 3 GHz, as section 4 says.

**E2. One room and a breathing person (gprMax 2D, 2 GHz)** (`sim/e2_breath.py`, `results/e2/`)

- Setup: 3 m by 4 m model, 1 mm cells, 12 million cells, about 11,900 time steps. 20 cm concrete outer wall, brick room behind it, person as a 36 by 22 cm water-like box ($\varepsilon_r$ = 50, $\sigma$ = 1 S/m) 1.5 m behind the wall. Chest positions 0, 1, 2, 3, 4, 5 mm toward the radar, one run each (exact on the 1 mm grid). A 32 s breathing signal at 0.25 Hz, 20 samples per second, was built by interpolating the echo between neighbouring positions. Then section 6: remove the average over time, take the range bin that moves most, FFT over time.
- Note: at 6 GHz the body needs 0.7 mm cells; gprMax reports 7.5 cells per wavelength inside the body. Run with `--allow-underresolved`. The body's inside is under-resolved; its surface echo, which is what the radar sees, is resolved.
- Breathing rate found: 0.2502 Hz (true 0.25). With added noise at 0 dB and at −10 dB signal-to-noise per sample: 0.249 and 0.248 Hz. The moving echo sits at 17.1 ns, which matches the person's distance including the wall shift. Picture: `results/e2/e2.png`.
- A second, weaker moving line appears about 10 ns later: the person's echo bounced off the back wall. This "breathing ghost" sits about 1.5 m behind the real person, so a people detector must expect copies of each person deeper in the room.
- Phase swing for 5 mm at 2 GHz (section 6 formula): 0.42 rad (**modelled**), easy to see, as the plan says.
- CPU against GPU on this 12-million-cell model: GPU 66 s, CPU (16 threads) 310 s, so the GPU is about 4.7 times faster. The CPU run shared the machine with other jobs, so its time is pessimistic. Rule: GPU for anything above about a million cells.

**E3. Fake building in Sionna RT** (`sim/building.py`, `sim/e3_scene.py`, `results/e3/`)

- Building (picture `results/e3/e3_building.png`): 12 m by 8 m, two floors of 3 m. Outer walls 25 cm concrete, inner walls 12 cm brick, floor slab and roof 20 cm concrete with a stair hole. Ground floor: two rooms south, a corridor, two rooms and a stairwell north; doors 0.9 m wide and 2.1 m high; front door in the south wall (the drone's way in). First floor: three rooms south, two north. Person P1 standing in the north-east ground-floor room, P2 in the south-west first-floor room ($\varepsilon_r$ = 50 boxes). Concrete floor-level ground around the building.
- Trucks: 3 m from each wall. Each truck has transmitters every 1 m and receivers every 5 cm along its side, one row per floor (masts at 1.5 m and 4.5 m; receivers 15 cm lower). 64 transmitters, 1,204 receivers, 77,000 links per floor. Channel response from 1 to 3 GHz in 401 steps of 5 MHz (2 GHz of bandwidth gives 7.5 cm range sharpness; 60 m unambiguous path).
- Paths: reflection and transmission through walls, up to 5 interactions. At 3 interactions, 21% of links had no path at all, because crossing the ground floor south to north passes 4 walls and each crossing counts as one interaction. At 5, 99% of links have paths. Run time: about 17 s per floor per case. Three cases per floor: building with still people, people moved 5 mm, ground only.
- **Sionna's walls add no delay.** Sionna RT 2.2.1 models a wall as a thin slab: the strength and phase of what passes through are computed at one frequency, and the path is drawn straight through. Test (`sim/e3_slabcheck.py`): one 25 cm concrete slab between a sender and a receiver 10 m apart. Physics (5.3, confirmed by E1): the pulse should arrive as if it travelled 10.322 m. Sionna: 10.000 m at 1.5, 2.0 and 2.5 GHz. So raw Sionna data cannot test wall compensation, and an imaging method tuned on raw Sionna data would fail on real walls.
- Fix used: each path's channel response is rebuilt from Sionna's own coefficients plus the missing delay of every wall it crosses, $t(\sqrt{\varepsilon_r - \sin^2\theta} - \cos\theta)$, using the actual crossing angle. Checks: without the extra delay, the rebuilt response equals Sionna's to 3×10⁻⁶; with it, a link straight through the building (two concrete and two brick walls) arrives 0.878 m late against 0.879 m predicted. A side lesson for later: `paths.a` and `paths.cir()` differ by a phase factor per path; only `cir()` matches `cfr()`.

**E4. Rebuild and score** (`sim/e4_image.py e4`, `results/e4/`)

- Echo data: building minus ground-only response. The ground-only response is what each truck measures on open flat ground (its own antenna coupling and ground bounce), so a real system can record it once and subtract it.
- Back-projection (5.7) on a 10 cm grid, one slice per floor, then 20 cm cubes for scoring (5.1 targets). Two sets of sender-receiver pairs: "intra" (sender and receiver on the same truck, 20,000 pairs) and "multi" (also pairs between neighbouring trucks). Three compensation settings: none; "phys" (each leg that crosses an outer wall gets the extra delay $t(\sqrt{\varepsilon_r - \sin^2\theta} - \cos\theta)$, legs through the known front door get none); "amp" (the same plus 15.6 dB of gain per wall crossing, the 5.2 loss of the 25 cm outer wall at 2 GHz). Wall rule fixed before scoring: a cube is wall if its strength is within 12 dB of the image maximum, then blobs shorter than 0.6 m are dropped (5.10, option 1).
- Results (wall error in cm / missed share / ghost share; targets under 30 / 5% / 10%):

| Pairs, compensation | Ground floor | First floor |
|---|---|---|
| intra, none | 17.5 / 46% / 28% | 14.3 / 38% / 23% |
| intra, delay | 21.3 / 49% / 35% | 18.2 / 41% / 29% |
| intra, delay + gain | 44.2 / 95% / 72% | 64.1 / 95% / 91% |
| multi, none | 18.0 / 64% / 28% | 18.4 / 69% / 28% |
| multi, delay | 22.7 / 69% / 36% | 21.9 / 70% / 33% |
| multi, delay + gain | 37.8 / 86% / 62% | 65.0 / 97% / 95% |

- No setting meets the 5.1 targets. The pictures (`results/figures/e4_plan.png`; also `results/e4/e4_grid_z1.5.png`, `e4_grid_z4.5.png`; all 12 variants per floor in `e4_z1.5.png`, `e4_z4.5.png`) show why: the four outer walls are mapped, and no inner wall is. The misses are almost exactly the inner walls (they are about half of the true wall length).
- **Why the inner walls are missed.** Their echoes are 34 dB below the outer-wall echo (measured in the image). That is the outer wall's 31 dB two-way loss (5.2 formula, 2 GHz) plus the weaker reflection of brick. A threshold at 12 dB below the maximum cannot reach them.
- **Wall compensation helps some inner walls, not all.** Strongest point within 60 cm of each ground-floor inner wall (multi pairs): with the delay correction it sits 5 cm off for the walls at y = 3.5 m, y = 5.0 m and x = 4.0 m, but 25 cm off for x = 5.0 m and 55 cm for x = 6.5 m. Without correction there is no single peak at all: across each long inner wall the image is a row of similar peaks about 0.7 m apart (`results/figures/e4_inner_walls.png`). An earlier draft of this entry said "30 to 35 cm off without correction"; a re-check did not reproduce that, so it is withdrawn. The scores get slightly worse with compensation only because the scored cubes are almost all outer-wall cubes, which the correction does not help.
- **Why adding gain fails.** After the 31 dB gain, the brightest things inside are not walls: (1) echoes that came through the open front door and were then boosted as if they had crossed concrete; their smeared side parts land just beside the door at x = 1.45 and 3.55 m; (2) a curved ghost (an ellipse of one strong echo seen by only some pairs); (3) the four outer corners. A flat gain amplifies every leak.
- **Also tried, chosen after seeing the data, and failed:** a local rule (wall if within 6 dB of the strongest cube within 1 m). Missed 87 to 99%. The wall images are dotted, not continuous: the outer walls show bright spots about every metre, the spacing of the transmitters, so within 1 m the weaker parts of a wall fail the rule.
- Lessons, in order of expected gain: (1) remove the outer wall's own echo before imaging (wall clutter mitigation by subspace projection, Amin's book, the chapter on wall clutter); (2) more transmitters (1 m spacing leaves a 1 m dotted pattern); (3) handle openings explicitly (a door is a hole in the compensation); (4) a second pass with the outer walls' echoes subtracted, then layer by layer (5.3).

**E5. Fit the walls by simulating again** (`sim/e5_fit.py`, `results/e5/`)

- Simplified version of 5.10, option 2, chosen to fit the time: the room layout is given, and only the positions of the five ground-floor inner walls are fitted. Start: the wall positions read off the E4 image (peaks within ±0.6 m of each wall). Loss: mismatch between the measured and modelled range profiles (multi pairs, 16 transmitters, every second receiver), as a share of the measured energy. Search: move one wall at a time by ±5, 10 or 15 cm, keep the best, two sweeps (60 Sionna runs, 84 s). People are left out of the model.
- Start errors: 5, 5, 55, 5, 55 cm (mean 25 cm; the two vertical walls at x = 5.0 and 6.5 m were 55 cm off). After the fit: 15, 0, 40, 5, 45 cm (mean 21 cm). A longer second run (steps up to ±30 cm, four sweeps, 208 runs, 332 s) lowered the loss further, from 0.113 to 0.092, but the mean error rose to 31 cm.
- **Why: the ray tracer's random noise is as big as the signal.** Re-running the same three layouts once more gave a loss of 0.092 for the true layout, 0.116 for the E4 start and 0.104 for the long fit's answer, which had scored 0.092 during the fit. So the true layout does have the lowest loss, but the same layout scores up to about 0.01 apart from run to run, and the search kept the lucky draws. Sionna's path solver is not deterministic unless asked (its documentation says so); two runs of one scene differ by 0.1% of the whole channel. That is small against the direct path but large against the echo left after subtracting the ground-only response, which is what every method here uses.
- Fix for next time: `PathSolver(deterministic=True)`, now an option in `sim/e3_scene.py`. It needs much more GPU memory (measured: 34 GB for 4 transmitters at 10⁵ rays), so run 1 transmitter at a time with 5×10⁴ rays. The same noise also limits E4 and the people test (below).

**E6. Path** (`sim/e6_path.py`, `results/e6/`)

- Planning grid 5 cm, made from the 20 cm cube map; walls inflated by an exact distance transform; A* (8 directions); then straight-line shortcuts. Flight height 1.2 m. Start 3 m outside the front door, goal 1 m west of P1. A* takes 0.01 to 0.06 s, so replanning in under a second (section 7, step 8) is easy at this size.
- On the E4 map (ground floor, multi, delay compensation): a path is found at every inflation (55, 30, 20 cm), 12.7 m long, and it **goes through three true inner walls** (x = 5.0 m, y = 3.5 m, y = 5.0 m) and grazes the front-door frame, because the map has no inner walls. This is the plan's warning in 5.1 ("a missed wall is a crash") happening in simulation.
- On the true map: with the plan's 55 cm inflation (section 7) no path exists, because the doors are 0.9 m wide. With 30 cm (21.00: drone radius 15 cm, door edges measured onboard to 5 cm, tracking 10 cm) the path is 14.6 m and keeps 21.5 cm from every true wall. With 20 cm it keeps only 12.4 cm, less than the drone's 15 cm radius. Picture: `results/e6/e6.png`.
- `results/e6/path.json` carries the true-map path (30 cm inflation) for D2, marked as planned on the true map.
- D2 flew this path and touched a wall by 1 cm at door speeds of 3 and 5 m/s: 21.5 cm from the wall leaves only 6.5 cm beyond the drone's 15 cm radius for tracking error. The drone agent recommends planning 0.35 m from walls. At 35 cm a 0.9 m door still leaves a 20 cm wide band for the drone's centre (**modelled**, not yet planned).

**E7. How many sides need a truck?** (`sim/e4_image.py e7`, `results/e7/`)

- Same data and method as E4 (multi pairs, delay compensation, −12 dB rule), keeping only the trucks on the chosen sides. Run time 364 s for both floors.

| Sides | Ground floor (error cm / missed / ghosts) | First floor |
|---|---|---|
| South only | 21.9 / 79% / 33% | 21.0 / 75% / 32% |
| South + east | 23.0 / 93% / 36% | 20.9 / 92% / 29% |
| South + north | 20.9 / 55% / 31% | 20.6 / 50% / 31% |
| South + east + north | 22.0 / 82% / 35% | 21.6 / 82% / 33% |
| All four | 22.7 / 69% / 36% | 21.9 / 70% / 33% |

- What the pictures show (`results/e7/e7_z1.5.png`): each truck maps the outer wall in front of it and almost nothing else. A wall seen side-on from another truck does not show, because its echo goes away from that truck (a flat wall reflects like a mirror at these wavelengths). So you need a truck on every side whose wall you want mapped, and inner walls that face no truck need another method.
- The missed share does not fall steadily with more sides. Adding east to south makes it worse (79% to 93%). The −12 dB rule is relative to the brightest cube, and the north-east corner seen from the east truck is brighter than any part of the south wall, so parts of the south wall drop under the line. South + north scores best only because those are the two long walls. The rule, not the information, decides these numbers. Next time normalise each truck's image before adding them.
- Re-run later that evening on the noise-free data, with same-truck pairs only (`CLEW_DET=1 python sim/e4_image.py e7n`, 26 s on 8 cores), each truck's image either added as is or first scaled to its own maximum (missed share):

| Sides | Ground floor, as is | Ground floor, scaled | First floor, as is | First floor, scaled |
|---|---|---|---|---|
| South only | 79% | 79% | 75% | 75% |
| South + east | 77% | 77% | 68% | 68% |
| South + north | 55% | 56% | 50% | 50% |
| South + east + north | 61% | 58% | 47% | 44% |
| All four | 52% | 48% | 36% | 32% |

- With same-truck pairs the missed share falls with every added side, as expected. So the odd jump in the first table came from the pairs between neighbouring trucks: the corner echoes they add are the brightest points and push whole walls under the rule. Scaling each truck to its own maximum takes off another 3 to 4 points with all four sides. Wall error and ghosts stay at 18 to 22 cm and 29 to 37% throughout. Use same-truck pairs, all four sides, each truck scaled.
- Small sign of hope: the south truck alone shows the western part of the inner wall at y = 3.5 m, through the 25 cm concrete outer wall.

**E8. Clock error between trucks** (`sim/e4_image.py e8`, `results/e8/e8.json`; finished 21:12 after a restart, 1,201 s)

- Each truck gets a random clock offset (normal, standard deviation σ), applied as a phase ramp to every pair that uses that truck's transmitter or receiver. Multi pairs (which need the trucks' clocks to agree), delay compensation, −12 dB rule, ground floor, 2 random draws per σ. Baseline: each truck imaged alone and the magnitudes added (immune to clock offsets).
- Results (simulated, wall error cm / missed share / ghost share):

| σ | Draw 1 | Draw 2 |
|---|---|---|
| 0 ps | 22.7 / 69% / 36% | 22.7 / 69% / 36% |
| 10 ps | 22.9 / 70% / 36% | 22.9 / 72% / 36% |
| 30 ps | 23.7 / 75% / 36% | 22.2 / 72% / 33% |
| 100 ps | 22.9 / 73% / 36% | 24.2 / 69% / 38% |
| 300 ps | 21.0 / 61% / 34% | 24.6 / 80% / 40% |
| 1000 ps | 25.8 / 87% / 42% | 21.9 / 55% / 36% |
| Each truck alone, magnitudes added | 20.5 / 47% / 33% | |

- The per-truck sum (no shared clock needed) beats the shared-clock image at every σ, including zero clock error (47% missed against 69%). So with this image-forming method, adding the trucks coherently costs more than it gains, and the clock question does not decide anything yet. The same cause showed in E7: pairs between neighbouring trucks add bright corner echoes that push whole walls under the −12 dB rule.
- From 300 ps the two draws split widely (61% and 80% missed), so the image becomes a matter of luck. The first damage shows at 30 ps, which fits the 31 ps rule of section 5.6.
- Decision evidence: build the first system without a shared clock between trucks (each truck coherent on its own). Revisit when the mirror method (E10 below) is tested with cross-truck pairs.
- A run on the noise-free data with 6 draws per σ was started at 21:05 (`CLEW_DET=1 CLEW_SEEDS=6`, output `~/clew/e4D/e8.json`).

**E9. Shadow mode with echo mode** (`sim/e4_image.py e9`, `results/e9/`)

- No new simulation: the links between trucks on different sides already cross the building, so the E3 data set gives 55,787 (ground floor) and 56,433 (first floor) shadow links. Strength drop per link = ground-only strength minus building strength, averaged over 1 to 3 GHz. Ellipse weights (5.8), width 0.1 m; Tikhonov smoothing with $\alpha$ = 0.1 × trace($W^TW$) / trace($Q^TQ$), set before scoring. Fusion (5.9): echo log-odds = (strength in dB + 12) / 6, clipped to −2 to 4, plus the shadow log-odds. Run time 20 s for both floors.
- Results (wall error cm / missed / ghosts):

| Layer | Ground floor | First floor |
|---|---|---|
| Echo only (E4, multi, delay) | 22.7 / 69% / 36% | 21.9 / 70% / 33% |
| Shadow only | 39.2 / 48% / 69% | 38.5 / 52% / 71% |
| Echo + shadow | 31.2 / 93% / 71% | 30.3 / 85% / 65% |

- Shadow mode misses fewer walls than echo mode (48% against 69%), so it does carry information about the inner walls that echo mode lost. But its map is blotchy (picture `results/e9/e9_z1.5.png`), so ghosts rise to 69%. A 2D shadow map from 1 to 3 GHz links cannot resolve 12 cm walls: each link's ellipse is about 0.5 to 1 m wide at the middle of the building.
- The fused map is worse than either layer, because the shadow log-odds are positive almost everywhere and push nearly every cube over the line. The two layers need calibrating (the chance that a cube is wall given each layer's value, measured on scenes with known truth) before they are added. A hand-picked sum does not work.
- Unplanned finding: the strongest single feature in the ground-floor shadow map is a ring about 1 m across centred on person P1 (10.8, 6.8). A standing person ($\varepsilon_r$ = 50, lossy) blocks the links through them more than a brick wall does. Shadow links may be a cheap second way to find people; this was not tested further.
- Also tried, after seeing the data: wider ellipses (0.3 m) and 10 times the smoothing. Ground-floor fused result 20.0 cm / 79% / 37%, first floor 36.6 cm / 78% / 62%. Better on one floor, worse on the other, so it is not a fix.

**People layer: breathing in the whole building** (`sim/e4_image.py people`; not finished)

- Method (6, simplified): two snapshots of the building with both people's bodies moved 5 mm apart, subtract, back-project the difference (multi pairs, delay compensation). The brightest point should be the person.
- First run, on the E3 data: failed. The brightest point was at the north-west corner (−0.15, 7.95), 11 m from P1, on both floors and at every noise level.
- Cause, measured on 8 east-side transmitters: running the identical scene twice changes the channel by 0.10%; moving the people 5 mm changes it by 0.39%. So the ray tracer's own run-to-run noise is a quarter of the breathing signal and is spread over every path in the building, while the breathing change sits on the few paths that touch a person. The difference image picked the noise.
- Second run, with `PathSolver(deterministic=True)`: the still and moved cases were generated for both floors (1 transmitter per solve, 2×10⁴ rays, 12 to 16 s per case). The imaging step was running when the desktop went offline, so there is no result yet. To finish: `python sim/e4_image.py people` on the desktop (about 6 minutes); it uses the deterministic files automatically.

**Drone track (D0 to D3)**, run by a second Claude agent on the laptop CPU at the same time. Its own log is `drone/LOG.md`; copied here unchanged except for headings.

The drone-track agent wrote this log, with these status labels: **measured** = output of my simulation; **modelled** = formula result; **source** = plan section; **guess** = my choice. All runs used the laptop CPU (Intel i5-1135G7), Python 3.12 and numpy 2.5. ArduPilot SITL was not installed because it needs sudo and a long build; it stays an open item.

Files: `drone/common.py` (vehicles, building, A*, speed profile), `drone/sixdof.py` (6-DoF model, controller, path follower), `drone/d0.py` to `drone/d3.py`. Results in `results/drone/`.

**D0. Paper numbers** (`drone/`, `results/drone/`)

**Command:** `cd drone && python3 d0.py`
**Output:** `results/drone/d0.json`, printed table.

**Settings**
- Vehicle A, plan 8.6 baseline: 0.85 kg with 100 g payload (source 8.6), 38 N maximum thrust (Agilicious, source 21.2), drag area 0.02 m² (source 8.4).
- Vehicle B, 21.00 recommended: 0.75 kg with 80 g kit, TWR 4.8 loaded (source 21.00), drag area 0.015 m² (guess: front bumper, no cage).
- Reaction before braking: 0.17 s from 10 m/s and 0.20 s from 33 m/s (source 21.1: 88° swing 173 ms, 157° swing 207 ms).
- Corner radius 0.5 m, corner and braking acceleration 30 m/s² for the "plan rule" (source 7). Indoor cap 12 m/s (choice inside 21.00's 10 to 15).
- Building mission: 40 m outside dash from (2.5, -43) to (2.5, -3), then an A* path on the true map (10 cm grid, walls grown by 0.25 m) to a point 1.2 m from P1. Path length 54.5 m. Choice: this path is planned on the true map, not the E6 map.

**Results** (all modelled)

| | 8.6 baseline | 21.00 recommended |
|---|---|---|
| Mass | 0.85 kg | 0.75 kg |
| TWR loaded / empty | 4.56 / 5.16 | 4.80 / 5.37 |
| Push up / sideways / down | 3.56 g / 4.45 g / 1.0 g | 3.80 g / 4.69 g / 1.0 g |
| Push down-and-sideways 45° (plain quad) | 1.41 g | 1.41 g |
| Level top speed, no prop loss | 55.6 m/s | 62.0 m/s |
| Tilt at 33 m/s; share of thrust used | 57.5°; 41% | 53.1°; 35% |
| 0 to 33 m/s | 0.87 s, 15.4 m | 0.80 s, 13.9 m |
| 0 to 100 km/h (Agilicious measured 1.01 s) | 0.70 s | 0.65 s |
| Stop from 10 m/s (model / plain 3 g rule) | 2.83 m / 1.67 m | 2.77 m / 1.67 m |
| Stop from 33 m/s (model / plain 3 g rule) | 17.3 m / 18.1 m | 17.0 m / 18.1 m |
| Plan 8.2 worked example (plan rule / vehicle physics) | 7.01 s / 6.35 s | 7.01 s / 6.27 s |
| Fake building, doors at 3 m/s (plan rule / physics) | 5.71 s / 5.17 s | 5.71 s / 5.10 s |
| Fake building, doors at 8 m/s (plan rule / physics) | 5.04 s / 4.50 s | 5.04 s / 4.44 s |

Building mission times include 0.20 s for the outside pitch reversal and 0.06 s for each of the 5 indoor speed-up-to-brake switches (guess from 21.1). The outside leg takes about 2.2 s of the total.

**What this means**
- The plan's 8.2 worked example checks out: my recomputation with its own rule gives 7.01 s against the plan's "about 7 s".
- On paper the fake-building mission takes 4.4 to 5.7 s, well under the 10 s target.
- The 3 g rule underestimates stopping from 10 m/s by about 1.1 m, because it leaves out the 170 ms needed to swing the thrust before braking. From 33 m/s the two methods agree within 1 m, because drag helps the braking.
- The paper dash is optimistic: it reaches 100 km/h in 0.65 to 0.70 s, while Agilicious measured 1.01 s. The formula ignores tilt-up time and propeller thrust loss at speed. D1 measures how much this matters.

**D1. 6-DoF dash and stops** (`drone/`, `results/drone/`)

**Command:** `cd drone && python3 d1.py`
**Output:** `results/drone/d1.json`, `results/drone/d1.png`.

**Model** (`drone/sixdof.py`, modelled): rigid body, 4 motors in an X, thrust per motor with a 39 ms lag (source 21.1) after a 10 ms delay (guess), isotropic quadratic drag, inertia 1.3 to 1.5 × 10⁻³ kg m² (guess between the 21.2 and 21.3 values). Controller at 2 kHz: position PD (5 rad/s, damping 0.9) with acceleration feed-forward and drag compensation, a tilt-first attitude PD (18 rad/s) that turns the thrust axis by the shortest rotation and only damps yaw rate, and an allocation that keeps attitude torque first. Not modelled: INDI, propeller thrust loss at speed, wall and ground effects, battery sag, sensor noise.

**Model check.** Sideways force (measured on the model): half of 1 g after 106 ms, 90% after 144 ms; for 30 m/s², half after 117 ms and 90% after 164 ms. A 1 m step settles with no overshoot, 90% reached in 0.59 s, the same along an axis and along a diagonal. This sits between the 21.3 simulation (75 ms to half of 1 g) and the Agilicious-class swing in 21.1 (173 ms for 88°). Faster attitude gains (30 and 45 rad/s) oscillated, because of the 39 ms motor lag. Real drones fix this with INDI (21.7).

**Settings**
- 60 m dash: reference from a point-mass profile using a share of the ideal level-flight acceleration, re-timed with a 0.15 s moving average so acceleration is continuous.
- Stops: steady cruise at 10 or 33 m/s for 0.6 s, then a stop command.
- Choice: reference margin 0.60, which is about 28 m/s², the plan's 3 g. Tested margins (measured, vehicle B, with the first attitude controller; the final controller gives 3.69 s at 0.60):

| Margin | Flown time to stop at 60 m | Peak speed | Overshoot | Worst tracking error |
|---|---|---|---|---|
| 0.85 | 3.81 s | 36.1 m/s | 2.27 m | 2.32 m |
| 0.70 | 3.63 s | 33.7 m/s | 0.19 m | 1.00 m |
| 0.60 | 3.74 s | 33.6 m/s | 0.01 m | 0.72 m |
| 0.50 | 3.96 s | 33.5 m/s | 0.00 m | 0.46 m |

**Results** (measured, margin 0.60)

| | 8.6 baseline | 21.00 recommended |
|---|---|---|
| 60 m dash, flown time to settle at the end | 3.76 s | 3.69 s |
| Same dash, point mass at full limits (D0 method) | 2.58 s | 2.54 s |
| Peak speed; overshoot | 33.5 m/s; 0.00 m | 33.6 m/s; 0.01 m |
| Largest tracking error in the dash | 0.48 m | 0.53 m |
| Largest tilt; largest height error | 90.4°; 0.10 m | 92.2°; 0.11 m |
| Stop from 10 m/s (6-DoF / D0 model) | 2.50 m / 2.83 m | 2.42 m / 2.77 m |
| Stop from 33 m/s (6-DoF / D0 model) | 17.9 m / 17.3 m | 17.4 m / 17.0 m |
| Time to slow below 0.2 m/s from 10 / 33 m/s | 0.38 s / 1.12 s | 0.37 s / 1.07 s |

**Picture:** `results/drone/d1.png`: dash speed and tilt against time, tracking error, and speed against distance for both stops, with the D0 stop distances as dashed lines.

**What this means**
- Stopping distances from the 6-DoF model agree with D0 within 13%. The D0 stop formula can be trusted for planning; it is slightly long from 10 m/s and slightly short from 33 m/s.
- The dash takes about 1.2 s longer flown (3.69 s) than on paper (2.54 s). The time goes into tilting up from hover, the slower reference, and settling at the end. Section 8.2's outdoor estimate of 2.7 s for 60 m is about right only if the vehicle may pass the opening at 5 m/s instead of stopping.
- The largest tilt, 90 to 92°, happens when the thrust flips from speeding up to braking: the attitude overshoots the 80° command limit for a moment. This is a weakness of the simple attitude PD, and a real controller would limit it.
- Pushing the reference above 70% of the ideal acceleration makes the vehicle fall behind and then over-speed (36 m/s, 2.3 m overshoot at 85%). A real vehicle needs a smooth, jerk-limited reference, or MPC, to use its full thrust.

**D2. Fly the path through the fake building** (`drone/`, `results/drone/`)

**Command:** `cd drone && python3 d2.py`
**Output:** `results/drone/d2.json` (summary, flown x, y, speed and wall gap every 10 ms, planned path and speed, true wall boxes), `results/drone/d2.png`. Tuning runs: `results/drone/d2_sweep*.txt`.

**Settings**
- Paths. (a) The E6 file `results/e6/path.json`, variant `true_map_r0.3`: 30 cm inflation, 14.6 m indoors. Its own note says every path on the rebuilt E4 map crosses a true wall because inner walls are missing, so E6 planned it on the true map. This path is therefore also "planned on true map, not the E6 map". (b) For comparison, my own A* path on the true map with walls grown by 0.33 m. Both start with a 40 m dash from (2.5, -43) and end at (9.6, 6.8), 1.2 m from P1.
- Vehicle B (21.00 recommended), same 6-DoF model as D1.
- Path following (choice, the contouring idea of 21.7): the drone is projected onto the path; planned speed and acceleration are read 0.15 s ahead; the corner push is read 0.08 s ahead and uses the larger of actual and planned speed.
- Speed plan: corners at 15 m/s² on a 0.5 m radius (choice after the sweep below; plan section 7 says 30 m/s²); 3, 5 or 8 m/s within 0.5 m of each door centre (3 from 21.10, 8 from 21.7, 5 between); indoor cap 12 m/s; acceleration 60% of the vehicle limit and at most 12 m/s² below 12 m/s (guess, see below).
- Mission time: until the drone is within 0.3 m of the goal and under 2 m/s. Contact: the 0.15 m drone sphere touches a true wall box.

**Results** (measured; D0's paper time for the same mission is 4.4 to 5.1 s with vehicle physics and 5.0 to 5.7 s with the plan rule)

| Path, door speed | Flown mission time | Planned time | Reaches front door | Smallest wall gap flown (planned) | Worst path error |
|---|---|---|---|---|---|
| E6 path, 3 m/s | 7.01 s | 6.43 s | 3.61 s | -0.011 m, contact (0.065 m) | 0.17 m |
| E6 path, 5 m/s | 6.33 s | 5.77 s | 3.29 s | -0.003 m, contact (0.065 m) | 0.20 m |
| E6 path, 8 m/s | 5.96 s | 5.43 s | 3.01 s | +0.009 m (0.065 m) | 0.21 m |
| Own path, 3 m/s | 6.74 s | 6.39 s | 3.61 s | +0.147 m (0.156 m) | 0.13 m |
| Own path, 5 m/s | 6.11 s | 5.73 s | 3.28 s | +0.126 m (0.156 m) | 0.21 m |
| Own path, 8 m/s | 5.98 s | 5.59 s | 3.16 s | +0.117 m (0.156 m) | 0.21 m |

Peak speed outside 32 m/s; peak speed indoors 7 to 9 m/s. The E6 path touches at (5.7, 4.8), next to the wall at y = 5.0, at 3.7 m/s: the planned line there leaves only 6.5 cm beyond the drone radius, and the drone drifts 8 cm toward the wall after the corner at (5.1, 4.7).

**Picture:** `results/drone/d2.png`: top view with true walls and the flown tracks, speed against time, and wall gap against time.

**How the numbers got here** (measured, kept because the failures are findings)
1. First runs touched walls in every case, with path errors of 0.7 to 3.6 m. A straight diagonal leg alone gave 1.4 m error: the yaw loop fought the tilt. A tilt-first attitude controller with yaw-rate damping fixed it (1.3 cm on the same leg).
2. The speed plan then switched between full speed-up and full braking every 1 to 2 m between doors. The force takes about 150 ms to swing, so the drone entered a corner at 3.5 m/s where the plan said 2.0 m/s and swung 0.2 to 0.3 m wide. Capping indoor acceleration at 12 m/s² and sizing the corner push to the actual speed cut the worst path error to 0.13 to 0.21 m.
3. Corners at the plan's 30 m/s² (section 7) on a 0.5 m radius gave 0.35 m path error and wall contact (`d2_sweep3.txt`). 15 m/s² is used.

**What this means**
- The flown mission takes 6.0 to 7.0 s, under the 10 s target and 1.2 to 1.9 s slower than D0's physics estimate.
- The flown line wanders up to about 0.2 m from the plan. A path needs at least drone radius plus this error, about 0.35 m, between its centre line and any wall. The E6 path (0.215 m at its tightest) is too tight for this controller; my 0.33 m path clears by 12 to 15 cm. Suggestion for E6: inflate by 0.35 m where the corridor allows it.
- Doors at 8 m/s save only 0.8 to 1.0 s over 3 m/s, because the 12 m/s² indoor cap sets the speed between doors.
- The plan's corner rule (30 m/s² at 0.5 m radius, section 7) does not hold on this model; 15 m/s², a larger radius or a better inner loop (INDI or MPC, 21.7) is needed.

**D3. Map error Monte Carlo: tilt only, canted rotors, CO2 gas** (`drone/`, `results/drone/`)

**Command:** `cd drone && python3 d3.py` (about 2 minutes on 4 processes)
**Output:** `results/drone/d3.json` (counts, rates and 95% intervals per vehicle, plus every run: contact, smallest gap, warning time, detection range, door, side, first contact place), `results/drone/d3.png`. The first, faulty run is kept in `results/drone/d3_first_run_stdout.txt`.

**Settings**
- Course: the indoor part of my own D2 path (true map, 0.33 m inflation), from 3 m outside the front door, at rest. Choice: not the E6 path, because it grazes a wall in D2 even with no map error.
- Map error (choice for "one wall 30 cm off the map"): in each run one of the two inner walls the path crosses (y = 3.5 or y = 5.0) is really 0.30 m off along its length, so its door is 0.30 m off. Random wall, random side.
- Detection: the drone sees the true door when it comes within R of it, R random 1.5 to 4.0 m, then acts after a random 20 to 60 ms (guesses within 21.3 and 21.6). It then shifts its path by the error near the door (full shift within 0.6 m of the door, ramped over 1 m) and brakes to 3 m/s through the door (21.10) at 12 m/s². Planned speeds are scaled by a random 0.8 to 1.0.
- Vehicles, all on the D1 model with 0.75 kg base: tilt only; canted rotors 15° (0.15 g sideways at once, 39 ms lag, lift times cos 15°, plus 70 g; 21.00, 21.3); CO2 gas (9 N, 1 ms valve delay plus 1.5 ms rise, 7 N s per cartridge, plus 55 g; 8.5, 21.3). Choice: the side force fills only the part of the demand the tilted rotors cannot give yet, and the gas fires only while a dodge is on.
- 300 runs per vehicle and door speed. The same seed gives every vehicle the same 300 scenarios. Two controls: no map error, and map error with no reaction. Planned door speeds 3 m/s (21.10) and 5 m/s.

**Results** (measured; 95% Wilson intervals; "harmful" = the 152 or 153 runs where trusting the map touches a wall)

| Vehicle | Contact, doors 3 m/s | Contact, doors 5 m/s | Deepest contact at 5 m/s |
|---|---|---|---|
| No map error (control) | 0/300 (0 to 1.3%) | 0/300 (0 to 1.3%) | none, smallest gap 0.15 m |
| Map error, no reaction | 152/300, 51% (45 to 56%) | 153/300, 51% (45 to 57%) | 0.11 m into the wall |
| Tilt only | 0/300 (0 to 1.3%) | 61/300, 20% (16 to 25%) | 0.02 m |
| Canted rotors 15° | 0/300 (0 to 1.3%) | 31/300, 10% (7 to 14%) | 0.01 m |
| CO2 gas | 7/300, 2.3% (1.1 to 4.7%) | 67/300, 22% (18 to 27%) | 0.07 m |

Warning time from reaction to door crossing: 0.25 to 1.3 s; under 250 ms in 0.7% of runs. Gas used: 3.4 to 3.5 N s of the 7 N s cartridge on average.

All contacts at 5 m/s happen at the first door, at (3.95, 3.55), 0.1 to 0.3 m past the door line, when the door is off to the outside of the right turn the path makes there. In those runs the gap does not improve with longer warning (flat from 0.3 to 0.75 s in the right panel of `d3.png`).

**Picture:** `results/drone/d3.png`: contact share per vehicle with 95% intervals for both door speeds, and smallest gap against warning time for the harmful runs at 5 m/s.

**First run, kept as a finding:** the first version had two faults. The path follower measured progress on the unshifted path, so it chased its own offset (tilt only touched walls in 99% of runs, worse than not reacting). The gas command froze the tilt while the gas was on, so the drone swung when the gas stopped (98% contact). Both are fixed above.

**What this means**
- A 30 cm map error at a door, trusted blindly, touches a wall in half the runs, the half where the door moved toward the path.
- With 3 m/s doors (21.10), seeing the true door 1.5 to 4 m ahead is enough for a plain tilt-only drone: 0 of 152 harmful runs touched. Canted rotors and gas add nothing here.
- With 5 m/s doors the contacts are grazes of 1 to 7 cm at one door. Canted rotors halve them (31 against 61 runs). Because the gap does not grow with warning time, the cause looks like my dodge scheme (a fixed path shift laid over a corner, not a re-planned path) rather than reaction speed. A re-planned path should be tested before reading much into the 5 m/s rates.
- CO2 gas did worse than tilt only in this model, and kept less clearance even in runs that passed. The likely reason is my gas logic: a 9 N push that switches off at once when the drone leaves the door zone. Do not use this result to reject gas; a gas command that fades out is needed first.

**Drone track: open items**
- ArduPilot SITL is not installed: it needs sudo and a long build. No D-step was checked against it.
- Not modelled: INDI (21.7), propeller thrust loss at speed, wall and ground effect, battery sag, sensor noise, the second floor.
- The simple attitude PD overshoots to 90 to 92° of tilt for a moment when speeding up turns into braking (D1).
- Plan section 7's corner rule (30 m/s² on a 0.5 m radius) did not fly on this model; D2 used 15 m/s² and capped indoor acceleration at 12 m/s². Both are my choices and should go back into the plan only after a better controller is tried.
- The E6 path leaves 0.215 m between its centre line and a wall; this controller needs about 0.35 m. Re-plan E6 with 0.35 m inflation where the corridor allows.
- D3: test a re-planned dodge instead of a shifted path, a fading gas command, and a sensor model in place of the simple range trigger.

**Sprint summary (simulated unless marked)**

- Works: the wall-delay physics (E1 matches 5.3 to within 0.5 cm, and the 5.2 loss formula to within 0.3 dB); the breathing rate through a wall (E2, 0.250 Hz found); the outer walls mapped from outside (E4); path planning in well under a second (E6); a 4.4 to 7 s mission time for the vehicle (D0 to D2).
- Fails: no setting met the 5.1 map targets. The inner walls are missed because their echoes are 34 dB under the outer walls' echoes. A path planned on that map goes through 3 real inner walls (E6). Shadow mode sees the inner walls a little but is too blurry, and adding it to the echo map by hand made the map worse (E9).
- One cause sits under several results: Sionna's random ray sampling changes the channel by 0.1% between runs, which is as big as the echoes left after subtracting the ground-only response. It spoiled the E5 fit, and probably weakens E4 and the people test. Use the deterministic solver from now on.

**Shortcuts that made the sprint fit in one session**

| What | How much work it removed | Check that it was safe |
|---|---|---|
| E2: simulate 6 chest positions, interpolate the 640 time samples of a 32 s recording | 6 gprMax runs instead of 640 (about 7 minutes instead of about 12 hours at 66 s per run; **modelled**) | breathing rate 0.2502 Hz against 0.25 Hz true |
| One E3 data set reused for E4, E7, E8, E9 and the first people test | no new ray tracing for four experiments | same numbers as E4 where they overlap (E7 "all four" = E4 multi) |
| Add the wall delay to Sionna's paths by formula instead of modelling thick walls | no change to the scene; one extra line per path | 0.878 m found against 0.879 m predicted through the building |
| One ray trace per batch of transmitters serves all 1,204 receivers | 8 solves per floor instead of 64 | 10⁵ against 10⁶ rays: 0.1% difference |

**The strongest version within reach, and the path to it** (each step tests the biggest open question first)

The strongest version this data supports: trucks that map every outer wall and the inner walls behind them to within 30 cm, find breathing people, and hand the drone a map with the unseen cubes marked unknown, so the drone senses for itself where the map is unsure.

1. Re-run E4 and E5 with the deterministic solver (about 1 hour). This tells whether the noise or the method is to blame.
2. Remove the outer walls' own echo before imaging (wall clutter mitigation by subspace projection, Amin's book). The outer-wall echo is nearly the same at every receiver along a truck, so it sits in the first few singular vectors of the data. Test: the missed share of inner walls in E4.
3. Normalise each truck's image before adding them, and treat open doors as holes in the wall compensation (E7, E4).
4. Calibrate the shadow and echo layers on a few generated buildings with known walls, then fuse them (E9). Test whether the ring around P1 in the shadow map holds up as a people detector.
5. Confirm the best method on one 2D slice in gprMax. Two different solvers agreeing is the check 22.8 recommends.
6. Fly D3 again with a dodge that re-plans, with every unknown cube treated as a wall.

Nothing found so far rules the idea out. The 34 dB gap is a measured number, and steps 2 to 4 each attack it directly.

**Next:** step 1 above, then step 2.

### 10 December 2026, late evening: steps 1 and 2 of the path, and the people layer again

The desktop restarted at 20:52 (it had dropped off the network for about 20 minutes, which killed the E8 and people runs). Everything below ran after the restart.

**How well the machine was used (measured).** Not well, at first. At 20:58, with the E5 fit on the GPU and three imaging jobs running, the GPU was 22 to 37% busy and held 3.4 of its 8.2 GB, and each imaging job used 1 of the 16 CPU cores (this NumPy work runs on one core). Imaging is most of the run time. Changes made:
- Back-projection now splits its pairs over 8 CPU cores (`backproject`, forked workers). Check: same image as one core to 2.5×10⁻¹⁶; 2 times faster (6.9 s down to 3.5 s for 5,000 pairs) while three other jobs shared the machine. The sides test (E7 re-run) then took 26 s.
- Up to five jobs ran at once: two on the GPU (Sionna), three on the CPU.
- With two noise-free Sionna jobs on the GPU, its memory was full (7.8 of 8.2 GB) but it was only 0 to 14% busy. The deterministic solver at one transmitter per solve is limited by memory, not by compute.
- Not done yet, and the next step for speed: back-projection on the GPU with Dr.Jit, which is already installed with Sionna (PyTorch and CuPy are not). It is one look-up and sum per pair and pixel, so a large gain is likely (guess: 10 to 100 times). For realism at the same memory, split the 1,204 receivers into four groups and run 8×10⁴ rays instead of 2×10⁴.

**Noise-free data.** Four more cases per floor with `PathSolver(deterministic=True)`: building with still people (`bldgD`), people moved 5 mm (`breathD`) and ground only (`emptyD`), 1 transmitter per solve, 2×10⁴ rays, 11 to 18 s per case (`python sim/e3_scene.py people`, `python sim/e3_scene.py emptyD`). Every E4 and E5 script takes `CLEW_DET=1` to use them; results go to `~/clew/e4D/` and `~/clew/e5D/`.

**Step 1a. E4 on noise-free data** (`CLEW_DET=1 python sim/e4_image.py e4`). Ground floor, −12 dB rule:

| Pairs, compensation | Noisy data (E4 above) | Noise-free data |
|---|---|---|
| intra, none | 17.5 / 46% / 28% | 18.5 / 50% / 30% |
| intra, delay | 21.3 / 49% / 35% | 22.2 / 52% / 36% |
| intra, delay + gain | 44.2 / 95% / 72% | 43.6 / 97% / 72% |
| multi, none | 18.0 / 64% / 28% | 17.8 / 63% / 27% |
| multi, delay | 22.7 / 69% / 36% | 21.7 / 65% / 34% |

The scores move by 1 to 4 points. So ray noise was not what held E4 back; the 34 dB gap between outer and inner walls is.

**Step 1b. E5 on noise-free data** (`CLEW_DET=1 python sim/e5_fit.py`, model with the same solver settings as the data, so the only difference at the true layout is the missing people). 61 Sionna runs, 174 s. Wall errors before 5, 5, 55, 5, 55 cm (mean 25 cm); after 5, 0, 70, 5, 60 cm (mean 28 cm). The loss moved only from 0.1406 to 0.1403. Moving any inner wall by up to 15 cm changes the loss in the fourth digit, while the people left out of the model leave 0.14 of mismatch. So the fit cannot see the inner walls either, for the same reason as E4: their echoes are tiny next to everything else. A fit like this needs the outer-wall and people echoes removed or modelled first.

**Step 2. Layer by layer** (`python sim/e4_image.py layered`, 5.3). Layer 1 is the normal image (intra pairs, delay compensation, −12 dB), which finds the outer walls. Layer 2 cuts each same-truck echo off 0.5 m (of path) after that truck's own outer wall, then images again, so the outer wall's echo is gone and the −12 dB rule runs relative to the strongest point inside the building. Map = layer 1 or layer 2. Ground floor, noisy data:

| Layer 2 setting | Error / missed / ghosts | Inner-wall cubes missed |
|---|---|---|
| none (layer 1 only) | 21.3 / 49% / 35% | 100% |
| delay compensation | 21.1 / 46% / 34% | 90% |
| delay + wall-loss gain | 26.5 / 44% / 43% | 81% |

- Layer 2 finds the first inner-wall pieces of the whole sprint: the western halves of the walls at y = 3.5 m and y = 5.0 m. Adding the wall-loss gain finds more inner wall (81% missed instead of 90%) but adds ghosts (43%), mainly the same curved ghost seen in E4.
- Is that just energy coming in through the open front door, which sits right in front of the brightest piece? Test (`layered_nodoor`, noise-free data): every leg that passes through the known door opening is dropped from layer 2. Inner walls missed: 89%, against 86% with those legs kept (same data). So the bright pieces are the y = 3.5 m wall seen through 25 cm of concrete. They sit 20 to 30 cm short of the true wall line (y = 3.2 to 3.3 m), and the curved ghosts stay (picture `~/clew/e4D/layered_nodoor_z1.5_amp_nodoor.png`).
- Same test on the noise-free data (`CLEW_DET=1 python sim/e4_image.py layered`): inner walls missed 90% (delay only) and 86% (with gain) on the ground floor, 64% on the first floor (ghosts 77%). Within a few points of the noisy-data numbers.
- First floor: layer 2 finds more inner wall (77% of inner-wall cubes missed, against 100% for layer 1), but ghosts jump to 71% and the wall error to 46 cm. The gain makes no difference there, because that floor has no door: every point inside gets the same gain, and the rule is relative.
- This is the right direction, but it is far from the 5% target. Next for this step: subtract the echo that comes through the door (the door is known from outside), and normalise each truck before adding.

**People layer on noise-free data** (`CLEW_DET=1 python sim/e4_image.py people`)

- Back-projection of the breathing difference (5 mm): the brightest point is 1.45 m from P1 on the ground floor (at P1's y, just outside the east wall) and 1.35 m from P2 on the first floor. Each image has one clear peak, 45 dB (ground) and 57 dB (first floor) above the median. With noise at 40 dB under the building echo the ground-floor peak lands 0.56 m from P1, by chance. None counts as found (the test needs 0.5 m).
- With the ray noise gone, the first run's 11 m error drops to about 1.4 m, which confirms the noise diagnosis for this test.
- Why it still misses (picture `~/clew/e4/people_z1.5.png`): the strongest change is a long curved streak that passes through P1. A streak like that comes from a few links whose signal passes through the body, which is shadow-mode signal; back-projection assumes a reflection and spreads it along the link's ellipse.
- So the breathing change was imaged with shadow mode as well (`people_rti`, same ellipse weights and smoothing as E9). First try (change in dB, links with no change left out): 2.0 m and 6.9 m off, peaks at the edge of the grid. Second try, chosen after seeing the first (linear change power for every link, so links that miss the person count too, as in variance-based tomography; peak searched inside the building only): 1.0 m from P1 on the ground floor, 4.2 m from P2 on the first floor. Better on one floor, worse on the other, so not a fix.
- What the people layer needs next: combine both, using links that pass through the body (shadow) together with echoes off it (back-projection), and use the breathing rhythm over many snapshots (section 6) instead of one 5 mm difference.

### 10 December 2026, night: E10 walls imaged as mirrors, and the move to two trucks

**E10. Walls as mirrors** (`sim/e10_specular.py`; check `python sim/e10_specular.py check`; noise-free data `CLEW_DET=1`; outputs `~/clew/e4D/` and `~/clew/e4D/gated/`)

- Why: back-projection treats every pixel as a point that scatters in all directions, so each echo is spread over an ellipse through the whole building. A flat wall reflects like a mirror. Interior walls run parallel or perpendicular to the outer walls (the assumption of Lagunas, Amin, Ahmad and Najar, J. Electronic Imaging 22(2), 2013, https://orbilu.uni.lu/bitstream/10993/25000/1/DEFINITIU.pdf, read in part). So for each candidate line y = y0 or x = x0 (2 cm steps), each antenna pair sees the line at one point only, where the mirror image of the transmitter, the wall and the receiver line up. The echo at that path length is added at that point, with the outer-wall delay of each leg as in E4.
- Self-check: a synthetic mirror at y0 = 3.50 m is found at 3.50 m.
- Speed (measured, same 57,072 pairs, one CPU core each): mirror method 27.9 s, back-projection 273.7 s, so 9.8 times faster. The work is pairs times candidate lines (about 1,050) instead of pairs times pixels (12,144).
- Ground floor, all four sides, gain on, noise-free (simulated):

| Rule | Wall error | Missed | Ghosts | When the rule was fixed |
|---|---|---|---|---|
| −12 dB of the strongest cube (E4 rule) | 0.4 cm | 26% | 0% | before scoring |
| Layered: outer walls, then the interior against its own strongest cube | 0.4 cm | 26% | 0% | before scoring |
| Straight runs: strength along 0.6 m lines, then layered | 8.0 cm | 14% | 8% | after the two rows above |
| Back-projection, same data (E4, for comparison) | 21.7 cm | 65% | 34% | before scoring |

- What the rows show: the mirror image puts the inner walls in the right places, but 15 to 25 dB under the outer walls, so the E4 rule keeps only the outer walls. The layered rule did not help because the strongest interior echo is the person P1 (box x 10.6 to 11.0, y 6.70 to 6.95), which the mirror image puts on the right spot. Measuring strength along 0.6 m straight runs (the plan's shortest wall, rule 5.10) removes compact blobs and keeps walls. This rule was designed after seeing the first two rows, so its numbers are optimistic for this building.
- Still missed on the ground floor: the three short walls perpendicular to the long sides (x = 4.0, x = 6.5 north rooms, x = 5.0 south rooms) and the middle of the y = 3.5 m wall. Ghosts: the person P1 and one patch near (4.3, 4.3).
- Caveat: the simulated walls are perfectly flat and the people are flat-sided boxes, both of which reflect like mirrors. This flatters the mirror method more than back-projection.

**E10 on the first floor, and the ground-bounce ghost**

- With the gain on, the first floor failed: 94% missed, 89% ghosts. Without the gain: 19% missed, 0% ghosts (E4 rule), but the straight-run rule then gave 13% missed with 68% ghosts.
- Cause (picture of both images checked by eye): a ring of false lines about 2 m inside every outer wall (x ≈ 2 m and 10 m, y ≈ 2 m and 6 m). The first-floor antennas are 4.5 m up. A wave that bounces off the ground on the way to or from the outer wall travels several metres further than the direct wall echo, so the imager places it inside the building. At 1.5 m height the extra path is short and the ghost stays next to the wall.
- Check on one antenna pair (south truck, x = 6 m, first floor): wall echo at 6.00 m of path, a second echo 18.8 dB weaker at 10.69 m, which equals the ground-bounce path √(6² + 8.85²) = 10.69 m. On the ground floor the same bounce is at 6.65 m, 13.6 dB weaker, which the imager puts next to the wall. So the diagnosis holds.
- Fix (`gate_ground`): the outer walls and the ground are known from outside, so for each pair whose antennas are both outside the same outer wall, the ground-bounce path is predicted by mirroring the transmitter in the ground and in the wall plane, and the echo from 0.3 m before to 1.3 m after it is cut from that pair's range profile. It took three tries. The first used a 0.15 m lead and left part of the ring. The second also cut a ground-wall-ground path, which cannot happen here and whose predicted length equals the direct wall echo, so it deleted the outer walls. The third (kept) cuts the single bounce only, measured from the wall's centre line, where Sionna's thin-slab walls reflect.
- Ground floor after the cut: 8.3 cm, 14% missed, 9% ghosts (unchanged). First floor after the cut, no gain: the ring is gone (picture checked). E4 rule: 0.4 cm, 19% missed, 0% ghosts, which is the outer walls only. Straight-run rule: 34 cm, 16% missed, 45% ghosts, because two straight false bars at y ≈ 0.8 m (x 0.5 to 2.2 m and 7.5 to 9.5 m) are as strong as the dim inner walls. Their cause is not known yet. The first floor's vertical inner walls (x ≈ 4 m and 8 m) do not show at all.
- With the gain on, the first floor stays broken after the cut (97% missed, 87% ghosts): the 31 dB gain lifts interior clutter above the outer walls. Gain is therefore off for the first floor results that follow, and the same choice is reported for the ground floor.

**E10 with two trucks: each truck on its own clock, interior walls kept only where both opposite trucks agree** (`python sim/e10_specular.py fused`, `~/clew/e4D/gated/e10_fused.json`)

- Rule (fixed before scoring, one implementation slip corrected and logged in the code): each truck images on its own clock, as E8 recommends. Layer 1, the outer walls: the per-truck images added, E4 rule. Layer 2, the interior: per wall direction, the geometric mean of the two opposite trucks' images (south and north for walls along x, east and west for walls along y), then the straight-run rule. A real wall halfway in is seen from both faces at the same place. A multi-bounce echo lands in different places for the two trucks and drops out. The first try applied the agreement image to the outer walls too and removed them, because each outer wall is seen strongly by one truck only.
- Results, noise-free, ground-bounce cut on, gain off (simulated):

| Layout | Ground floor: error / missed / ghosts | First floor: error / missed / ghosts |
|---|---|---|
| Two trucks parked south and north, agreement | 0.8 cm / 52% / 0% | 3.7 cm / 41% / 3.4% |
| Two trucks moved round all four sides, agreement | 0.5 cm / 23% / 0% | 2.6 cm / 7.9% / 2.4% |
| Same, without agreement (images added, straight-run rule) | 0.2 cm / 25% / 0% | 33 cm / 17% / 42% |
| Two trucks parked on adjacent sides (south and east), images added; no opposite pair, so no agreement test | 0.2 cm / 62% / 0% | 35 cm / 58% / 43% (plain E4 rule: 0 cm / 59% / 0%, which is the outer walls only) |
| One truck, south only | 0.3 cm / 77% / 0% | 37 cm / 74% / 46% |
| Back-projection, four sides, same data (E4) | 21.7 cm / 65% / 34% | see E4 |

- With gain on, the ground floor finds more inner wall (four sides, images added: 15.5% missed, 6.8% ghosts) but the first floor fails whatever the rule (88 to 99% missed). One method has to serve both floors, so gain stays off.
- What this says about two trucks: parked on two opposite sides they find about half the walls with almost no ghosts. They miss every wall perpendicular to their sides (the vertical inner walls), since a mirror can only be seen from in front. Driving them round to the other two sides finds 77% (ground floor) and 92% (first floor) of wall cubes with 0 to 2.4% ghosts and 3 cm error or better, at twice the scan time. Plan 5.1 asks for under 5% missed; the first floor is 2.9 points short, the ground floor 18 points short.
- Inner walls alone (cubes more than 0.4 m inside, same scoring), layout C: ground floor 88% missed, 0% ghosts; first floor 41% missed, 7.6% ghosts. So the ground-floor 23% is nearly all inner wall: the outer walls are found and almost no inner wall is. Layout A gives the same 88% on the ground floor and 51% on the first floor. (Found by the figures agent, re-measured here.) Cause, from the picture: on the ground floor two or three spots on the y = 3.5 m and y = 5.0 m walls are about 25 dB stronger than any other interior echo, so a threshold set from the interior maximum keeps only those spots.
- Why only there: the hot spot sits at x = 2.5 m, right behind the open door in the south outer wall (x = 2.0 to 3.0 m), which exists on the ground floor only. Echoes through the door skip the 31 dB two-way wall loss, so the inner wall behind it outshines the others. The first floor has no outer door and no such spot.
- Tried once, 21:53, rule written after seeing that picture and not tuned: a local threshold (CFAR, 6 dB above the median of the surrounding 2.2 m, floor at −25 dB). Ground floor, layout C: 18.8% missed, 2.4% ghosts, inner walls 71% missed. First floor: 4.7% missed but 34.5% ghosts. It helps one floor and breaks the other, so it is not adopted.
- Tried second and last, 21:56, also written after the picture: the same agreement rule, but the interior threshold is set 12 dB under the 99th percentile of interior values instead of under the maximum, so a few hot spots cannot set it (`walls_pct`). Results, layout C: ground floor 2.9 cm / 18.8% missed / 2.0% ghosts (inner walls 71% missed); first floor 5.2 cm / 6.1% / 6.4% (inner walls 31% missed). Layout A: 48% / 3.0% and 41% / 9.0%. Layout B: 59% / 5.7% and 58% / 43%. Against the max rule it finds more wall on both floors and keeps ghosts under 10% on both, so it is the current best. Wall error and ghosts now meet plan 5.1 on both floors with layout C; missed does not (18.8% and 6.1% against 5%).
- Honest count: six thresholding rules have now been tried on this one building (E4's global rule, layered, straight runs, agreement with max, CFAR, agreement with the 99th percentile), and only the first was fixed before any scoring. The gain from the last four may partly fit this building. A second building or a re-seeded people layout is the test that would show it.
- E5 started from the two-truck map (`sim/e5_from_e10.py`, `results/e5_from_e10/e5.json`, by an agent): three real wall pieces (0 to 1.5 cm off), one ghost, no walls along y. The fit lowered the loss by 0.2% and moved two pieces further off (to 3.5 cm and 25 cm). The loss drops only at the exact true position (checked in 1 cm steps from 4.85 to 5.15 m), so 5 cm steps have no slope to follow, and E5 cannot add or drop walls. E5 refines a map; it does not discover walls yet.
- Diffraction size check (`dfquick.py`, 2 transmitters, ground floor, all receivers): turning on edge diffraction changes the received signal by 3.7% (relative norm); adding diffuse scattering with coefficient 0.3 brings it to 5.6%. The wall echo dominates that norm, so the effect on the weaker interior echoes can be larger; the full rerun and its E10 scores answer that.
- **Held-out building 2** (`CLEW_BLDG=2 python sim/e3_scene.py b2`, then `CLEW_SFX=B2D ... fused`; same shell, different inner walls, outer door moved to x 7 to 8 m; no rule changed). Layout C, gain off, smooth walls: 99th-percentile rule 2.9 cm / 22% missed / 2.1% ghosts on the ground floor and 3.9 cm / 8.9% / 2.6% on the first floor; max rule 1.6 cm / 25.5% / 0.9% and 1.4 cm / 9.7% / 3.1%. Layout A: 51% / 3.1% and 40% / 3.5%. These match building 1 within 4 points, so on smooth walls the rules are not fitted to building 1.
- **Diffraction and diffuse scattering break the inner-wall result** (full ground-floor rerun, `CLEW_SFX=DF`, edge diffraction on, scattering coefficient 0.3 on every surface, `~/clew/e4DF/gated/e10_fused.json`, 22:05). The signal changes by 5.2% overall, but the interior fills with diffuse echoes. Layout C, gain off: agreement + max rule 44.3 cm / 10.2% missed / 68.6% ghosts; agreement + 99th percentile 46.8 cm / 0.6% / 71.8%; CFAR 11.9 cm / 23.8% / 22.6%; outer walls only (E4 rule on the summed image) 0.2 cm / 25.9% / 0%. Without scattering the same rules gave 2 to 3 cm and 0 to 2% ghosts. So the clean results above depend on mirror-smooth walls; with rough walls no rule tried keeps ghosts under 10% inside. Next: a lower coefficient (0.1) to find where it breaks, and a detector that tests a whole straight wall line against the diffuse floor around it instead of single cubes.
- Tried at 21:58 against the scattering failure, constants set once before scoring (`walls_line`): test each 1 m straight segment of the agreement image against the median 0.6 to 1.2 m to either side, keep a one-cube-thick peak 6 dB above it. Layout C: smooth walls, building 1: 5.9 cm / 14.2% missed / 9.5% ghosts (ground), 20.8 cm / 4.7% / 33.3% (first); building 2: 7.3 / 15.5% / 8.3% and 14.7 / 6.9% / 25.3%; with scattering 0.3: 22.8 cm / 18.8% / 34.8%. It finds more wall than any earlier rule but its ghosts fail plan 5.1 on the first floor and under scattering, so it is not adopted. Scattering remains unsolved by thresholding; runs at coefficients 0.1 and 0.03 were started at 21:56 to find where the method breaks.
- Sweep to find the cause (22:00, ground floor, layout C, gain off, same rules; each run 26 to 90 s): edge diffraction with no scattering: agreement + max 17.9 cm / 19.6% missed / 22.6% ghosts, 99th percentile 34.0 / 6.9% / 50.7%; scattering 0.03: 29.5 / 13.8% / 41.6% and 39.0 / 1.9% / 60.2%; scattering 0.1: 2.0 / 22.1% / 0.8% and 44.8 / 0.6% / 69.0%; scattering 0.3: see above. Outer walls only stays at 0.1 to 0.2 cm / 25.9% / 0% in every case. The signal differs from the smooth run by 3.5% to 3.8% for all three low settings and 5.2% at 0.3, so most of the change comes from edge diffraction, not scattering.
- So the cause is edge diffraction, and the earlier "diffuse floor" explanation was wrong. Door frames and wall ends act as point-like echo sources; a mirror imager smears each one along the lines through it, which shows up as speckle over the whole interior (picture checked). The one good result (scattering 0.1, 0.8% ghosts) does not fit the order of the others, so treat the agreement + max rule as unstable, not as fixed by scattering.
- Routes to test next (none run yet): (0) the strongest new lead, from the cause above: remove point echoes first, then image walls. Find the strongest point sources with back-projection, subtract their modelled echoes from each pair, repeat (the CLEAN method, Högbom 1974, used in radio astronomy), and run the mirror imager on what is left. Door frames and wall ends then become map features instead of ghosts. (1) Scattering level: Rayleigh's smoothness limit at 2 GHz is about 1.9 cm of surface height at normal incidence (λ/8, modelled), so plastered walls may sit at the low end, but brick joints, rebar and windows raise the effective value; the 0.2 to 0.5 range from Degli-Esposti et al. (IEEE TAP 2007) is a lead to verify. (2) Polarisation: a mirror keeps the wave's polarisation and a rough surface partly turns it, so a cross-polarised receive channel measures the diffuse floor and lets it be subtracted; Sionna has a cross-polarisation setting for diffuse scattering. (3) Averaging the image over several truck standoffs: walls stay put while the speckle pattern changes with geometry, which lowers the speckle spread (not its mean). (4) A tall vertical array on the truck to narrow the beam in elevation, which shrinks the lit outer-wall area that feeds the diffuse floor.
- Caveats: noise-free data; flat walls and box-shaped people favour the mirror model; the diffraction run was void (Sionna 2.2.1 needs `edge_diffraction=True` as well; the data changed by 4×10⁻⁸) and a rerun with edge diffraction and diffuse scattering (coefficient 0.3, lead to verify: Degli-Esposti et al., IEEE TAP 2007) is running.

**People v2 with receiver noise and a "nobody moving" case** (`sim/people2.py`, `results/people2/people2.json`, `results/people/detections.json`, by an agent; noise from the plan 5.4 link budget, all simulated)

- Threshold fixed from 20 no-motion scans before any breathing scan was scored. Fresh no-motion scans: a false alarm in 12 of 280 per method, 4.3% (95% interval 2.2 to 7.4%).
- Two trucks south and north, legal power (EIRP −11 dBm): the mirror model put its strongest detection 0.13 m from the ground-floor person and 0.16 m from the first-floor person in 100 of 100 noisy scans; still 100 of 100 at a 20 dB weaker stress level. Back-projection: 0.37 m on the ground floor, misses the first-floor person (2.0 m off) with every layout.
- Adding trucks did not help people: with south and east, or all four sides, the strongest first-floor blob was 3.5 to 7.9 m from the person.
- The ground-floor person also appears in the first-floor scan at (10.7, 4.9), 23.4 dB, because the imager assumes everyone is at antenna height (checked with only that person moving). A cross-floor check is needed before naming a floor.
- Caveats: the person is a flat-sided box that reflects like a mirror; one clean 5 mm shift of both people; thermal noise only; the detection radius was chosen knowing the truth.

**First end-to-end chain with no truth as input** (`python3 sim/chain.py run 50`, `results/chain/chain.json`, `results/chain/chain.png`, by an agent; ground floor, noise-free echoes, all simulated)

- Inputs: E10 wall maps (the earlier straight-run rule with gain, not the final agreement rule), goal from `results/people/detections.json` (it fell inside the true person box), estimated drone position with 30 ms delay, drift and noise. Truth used only to end a run on contact and to score. Still taken from the simulator: attitude and body rate, and the footprint and front door as stand-ins for a lidar and camera.
- Result: 0 of 1000 flights delivered (5 plans × 2 speeds × 2 drift values × 50). 980 hit the inner wall at x = 5 m, which the map leaves out and labels free; 20 hit the front door jamb. With two trucks south and north and unknown space forbidden, the planner refuses, because those trucks confirm no space inside as free.
- A weak echo is weak evidence of free space: stricter free thresholds (−35 to −60 dB) made the planner refuse; the looser −25 dB flew into the missed wall.
- On a route planned on the true walls (diagnostic, uses truth): at 2 m/s with 0.4% drift (source: Nissov, Singh, Alexis, arXiv 2603.23052, 2026) 149 of 150 runs delivered; at 1% drift (assumed) 71 of 150; at the D2 speeds 3 to 23 of 150.
- The final E10 rule still misses 71 to 88% of ground-floor inner-wall cubes, so a rerun with it is not expected to change the outcome. Next: free-space evidence a missed wall cannot fake, such as the drone checking each doorway with its own short-range sensor, then rerun this chain unchanged.

**Chain with an onboard depth sensor and replanning** (`sim/chain.py` mode sense, `results/chain/chain_sense.json`, by an agent, 22:26; all simulated)

- Added: a forward depth sensor (assumed: 4 m range, 90° view, 30 Hz, 2 cm noise; modelled by ray casting on the true walls from the true pose, with returns placed using the estimated pose), its own occupancy layer overriding the radar map, stop and replan with A* when the path is blocked, 2 m/s cap. One change after the first 80 partial draws (5 cm sensor cells, braking along the path, replan when slower than 0.2 m/s), logged in the code; it uses no truth.
- Delivered: 1 to 3 of 50 per case (four-side map with unknown forbidden: 3 at 0.4% drift, 2 at 1%; south-and-north map with unknown costed: 1 and 1). 38 to 42 of 50 still touched something: mostly the missed x = 5 m wall, also door jambs, and 2 to 9 flights touched the person after reaching them. 6 to 11 refused mid-flight. Median 4 to 6 replans per flight.
- The replanning loop is also at fault, not only the map: one flight on the exact true map hit a door edge, and 0.25 m clearance in 0.9 m doors leaves little room for 3 cm position noise plus braking distance. Next: brake distance tied to sensor range, slower approach near unknown space, and a stop distance from the person.

**Gates, 21:46 on 10 Dec 2026** (`GATES.md`, `tools/verify.py`, written by an agent, every check command read before approval, then run with `node ~/.claude/skills/unlazy/scripts/gate-check.mjs GATES.md`)

- 51 gates: 39 met, 12 unmet. Per experiment: ran 16 of 16, scored 16 of 16, passed 4 of 16 (E1, E2, D0, D1). Caption check: 0 mismatches in 159 claims.
- Unmet, with the reason the checker prints: E3 (no stored check of the patched wall delay), E4, E7, E8, E9, E10 (no map meets plan 5.1; E10's best is the first floor with two trucks moved round: 2.6 cm, 8% missed, 2% ghosts, but the same method misses 23% on the ground floor), E5 (two walls 40 and 45 cm off after the fit), E6 (the picked path was planned on the true map), D2 (2 of 3 paths along the E6 route touch a wall), D3, people, chain.
- One fix to the checker after its first run: E10 files were looked up at `results/results/e10/` (a doubled path), and the E10 pass check now also reads the final two-truck results in `e10_fused.json`.
- What each result takes from the simulator for free: `docs/realism-register.md` (24 rows).


**One side, furnished villa, laptop CPU, night of 11 to 12 Dec 2026** (`sim/villa.py`, `sim/walk.py`, `sim/oneside.py`, `sim/bench_librevna.py`, `results/oneside/`; desktop offline, Sionna RT 2.2.1 installed on the laptop in `.venv`; all simulated or modelled)

- Phase bug found in the channel build: Sionna's path coefficient already carries exp(−j2π·fc·τ) (tested: angle(a) equals −2π·fc·τ to 0.001 rad at 3.2 and 3.3 GHz). Building H(f) = Σ a·exp(−j2π·f·τ) with absolute f adds that phase a second time, so coherent sums over antenna pairs were not coherent; range peaks were unaffected. `sim/e3_scene.py` (E3 to E10, people, people2) built H this way, so their coherent images need a rerun before their numbers are trusted. `sim/walk.py` now uses (f − fc).
- Second bug in my own first run: some transmit and receive positions coincided, which put a 1/0 leakage term in the data. Receivers now sit 2.5 cm off the transmitters.
- M0-WALL: equivalent hollow block (εr 3.5, σ = 0.0543·f_GHz^0.268 S/m, 0.20 m) fitted to NIST IR 6055; Sionna gives 12.2, 13.6, 15.5 dB one way at 2, 3, 5 GHz against NIST 11.3, 15.0, 14.9 (gate verified).
- Villa: 15 × 12 m, two floors, 18 furniture pieces, 4 people, a cat, a pair of shoes, columns, stairs, clear and low-e windows, 2.5 m boundary wall 2 m out; walk at y = −3 m, chest pass (1.1/1.5 m) and raised pass (1.8/2.2 m), 45 cm panel pairs only, 1.6 to 4.8 GHz, depth 8, 200k rays, edge diffraction on; noise at the TDRA V4.0 peak limit (1 µW EIRP), energy matched to an 8 Tx × 16 Rx panel at 1.2 m/s.
- Facade statics (idea from land seismic): the facade echo shows its own windows (+5 to +9 dB), door (−73 dB at chest height) and columns (−30 dB); the imager now removes the block delay only where the facade is block. Without this, everything seen through a window lands 17 cm too close.
- Repeat echoes between boundary wall and facade appear 2.0 m behind every wall (the measured gap); ground-bounce copies 0.2 to 0.6 m behind. Removed by prediction from stronger echoes in front; runs under 1 m are called objects.
- Bench check before buying (modelled, LibreVNA spec sheet read: S21 dynamic range 85 min / 105 typ dB at 10 Hz IFBW to 2.94 GHz, 50 / 60 dB above): breathing person 2 m behind 200 mm block, two LP0965 antennas: 22 to 33 dB after 10 s at typical spec; 8 to 13 dB at worst-case spec (fails above 2.94 GHz). The receive LNA (ZX60-83LN-S+) covers the worst case, but the antenna-to-antenna leakage at 0.3 m spacing would then reach about +1.5 dBm against the −10 dBm input limit: space the antennas, add absorber, or lower output power.
- Wall results after three fixes (per-column noise floor, facade statics, repeat filter at the imager's own 1.83 m; A_bnd, chest and raised passes, 10 cm match): facade 100%, y = 5 m wall 40%, back wall 16% of facing length, 6% of kept wall detections false. Before the repeat fix the same run had 26% false; 81% of those were one line at y = 1.8 m. The detection settings were chosen while looking at this villa's scores, so these numbers are tuned on the test scene.
- Sway ruler (boundary-wall echo as a ruler, after a sign fix): 5 cm sway leaves 3.1 mm rms, echo loss 0.0 to 0.3 dB (was 1.3 to 2.9 dB); 10 cm sway leaves 6.2 mm, loss 0.2 to 1.2 dB.
- Mast above the boundary wall (iso elements): 3.0/3.4 m pass finds the y = 5 m wall 51%, back wall 0%, 66% false; 4.6/5.0 m pass finds the first-floor y = 6 m wall 98%, back wall 26%, 68% false. Sionna path list: the ground straight below echoes as strongly as the facade and the column-facade corners are no longer cut by the boundary wall.
- Corner rule from the corner image: 52 corners, 94% of drawn side-wall length false. Rejected. A look-count rule (a corner is seen from several 2.5 m stretches) is running.
- Router inside (`sim/wifi_inside.py`): router placed 0.3 m off; two true walls (x = 6 m, 0.05 m off; y = 5 m, 0.4 m off) among about 10 false planes. Weak as built.
- Line integration along walls (Lagunas et al. 2012 idea, Radon line at 0°): 0.25 m gives 59% found with 13% false against 52% / 6%; longer windows add more false walls than walls. Not adopted.
- Isotropic antennas were a realism error: with the 3GPP element (8 dBi, 65°) at the same EIRP, one pair at 4.6 m sees the ground below 18 dB weaker and a column corner 15 dB weaker, while walls gain 2 dB. Full reruns with that element are under way.
- Round 3 and 4 (12 Dec 2026, all simulated, panel element, 10 cm match; scripts in `sim/lab/`, results in `results/oneside/`):
  - E-series phase bug fixed in `sim/e3_scene.py` (`cfr_from_paths` now uses f − fc; checked against Sionna's cfr to 2.2e-6). Every result made with `e3_scene.simulate` before 12 Dec (E3, E5 fit, E5 from E10, people2, chain) needs a rerun. The other absolute-frequency phases (`e10_specular.py`, `e4_image.py`, `people2.py` synthetic point, `oneside.py` jitter) build channels from geometry and are correct.
  - Panel element against isotropic: the middle wall is found more often (A_bnd chest 40% → 58%) and false walls rise (6% → 33%), mostly a facade-edge smear at y −0.10 to −0.15 m.
  - Subtracting a ray-traced street-side model: halves mast false walls with a perfect model, loses half the gain at 2 mm / 2% model error and nearly all of it at 1 cm / 10%. Rejected as the main lever.
  - Mast false walls are street-side corner lines (boundary-wall base at apparent 1.71 m, facade base 2.49 m, roof edge 0.84 m from 4.6 m; matched 1.70, 2.50, 0.90 m in the map). A ghost mask from the street-side-only simulation removes them and works the same with a 1 cm / 10% wrong model.
  - Polarization (Sionna dual-pol): flat walls HH/VV phase 0° in 6 of 6 paths; wall corners 153° to 169° in 10 of 17, the rest seen past the 62° Brewster angle.
  - Held-out villa B (split ground wall at 4.25 m and 6.5 m, first-floor wall at 7.0 m): from the chest, the wall behind solid block is 2.5 to 4.8 dB over noise (0% found); from the mast at 3.0 m it is found over 59%.
  - The lever: whole-plan search (about 100,000 plans per floor in a small grammar, true plan not in the set). Facing-wall length error (missed + false over true): A ground 0.94 → 0.117, A first 1.53 → 0.071, B ground 1.02 → 0.217, B first 1.76 → 0.071; geometric mean about 12× lower. Remaining error is doors drawn as solid wall, and B's split point placed at x 12 m instead of 8 m. Side walls are still not seen. Figure: `results/figures/plan_search_villaB.png`.
- Round 5 (12 Dec 2026, all simulated, villa B held out; details and the levers table in `docs/research/one-side/levers_2026-12-12.md`):
  - Bigger plan grammar (any number of depth steps, dynamic programming): worse than the plan search on 3 of 4 floors with or without the 2.134 m room minimum of IRC R304.2 (A ground 0.261 and 0.285 against 0.117). Rejected; it follows furniture rows.
  - Side walls from a dual-polarized walk (`POL=VH` in `sim/walk.py`, `sim/lab/pauli.py`): corners flip HH against VV (153 to 165 degrees under the Brewster angle). The nearest corner shows 13 to 14 dB over the noise on both villas (A exact, B 0.3 m off); side walls found 28% on A and 0% on B. Fails the held-out test; corner echoes are 23 to 70 dB under the facade echo.
  - Doors: villa A's back wall is 12.9 dB brighter behind the doors of the y 5 wall (13 dB modelled). Not yet a rule: the facade windows add their own share.
  - Timing on this laptop's CPU: imaging plus ghost mask 12.1 s per walk, plan search 0.5 s per floor (measured).
  - Recipe of hardware, software, experiments and math: `RECIPE.md`.
- 2026-12-13 (round 7, simulated): 20-lens audit in docs/research/audit/ (PIPELINE.md). Repeat-echo filter cuts chest-height spray ghosts to 0.02 to 0.21 on held-out villa B. Diffraction was off in every walk (Sionna default); turned on, interior edge diffraction is as strong as wall echoes and the chest spray ghosts rise to 0.59 to 0.77. All earlier results are optimistic until re-run with diffraction. Next: point-echo removal (CLEAN) before wall imaging.
- 2026-12-13 (round 8, simulated): the diffraction ghosts come from horizontal edges parallel to the walk (boundary wall top, sills, lintels, slab edge), not from points. A moveout test across the two rows of a pass (Hampson 1986) cuts pole-row ghosts from 0.46 to 0.62 to 0.01 to 0.08 on A and held-out B; layer stripping lifts pole hits to 0.79 to 0.83. Hardware answers: walls from mast rows at 3.0 and 3.4 m; furniture from knee rows; sweep at most 10 ms per transmitter (modelled); pose at most 1 cm rms and 0.1% drift; band start 1.612 GHz costs nothing; 4 receive chains lose 0.06 in hits, 1 chain 0.17. Spec in docs/research/audit/HARDWARE_SPEC.md, goals in GOALS.md. Bug fixed: wall-loss term counted one wall seen at 10 heights 10 times (cat 162.9 dBsm).
- 2026-12-14 (rounds 9 and 10, knee rows, people; simulated unless marked; details in `docs/research/one-side/levers_2026-12-12.md`): Sionna's specular echo from a flat facet equals an infinite mirror, sigma = pi d^2, whatever the facet size (measured in the simulator: 0.1 m and 1 m plates both +14.5 dBsm at 3 m, +20.5 dBsm at 6 m; physical optics -8.4 and +31.6 dBsm at 3 m). Mesh bodies (people, cat, shoes) echo 20 to 50 dB too loud, so every people run on them (tags _pp_diffr, _pp2, slabfix, v2) is invalid for RCS and for the human or cat class, and its detection results are optimistic. Replacement: point bodies (`sim/lab/point_bodies.py`, Ram et al. 2010; modelled broadside RCS -0.3 to +1.2 dBsm for people, -12.1 dBsm for the cat); people goals C1 to C5 are re-running on it. Figure `results/figures/facet_mirror.png`. Retracing each frame adds fake motion (a 1 mm move changed the path count 1009 to 1006 and the channel by up to 19%, measured); frames now come from one trace plus a per-path phase shift for small moves. Knee rows: the polarisation test (abs(VV/HH) over 4 dB marks an edge) plus the facade back-face fix gives knee ghosts 0.15 / 0.09 / 0.17 on A and 0.11 / 0.05 / 0.20 on B, but only 4 to 6 objects per height against the 7 gate T6 requires. T6 passes only at +20 dB, i.e. 100 uW EIRP per tone against the TDRA limit of 1 uW, so at the legal limit T6 is NOT met. Bookshelf, fridge, oven, dining table and chairs get no knee dots even with noise off. Routes are open: a police exemption (E19) or knee imaging in the front rooms only. Four mistakes of the session are in `docs/research/audit/MISTAKES.md`.
- 2026-12-14 (round 11, point bodies, simulated unless marked; summary in `docs/research/audit/NIGHT_2026-12-14.md`): people as point scatterers over the traced house, echo set to Schultz's measured adult mean (-4.3 dBsm, source). A standing person is found on either floor in 12 of 12 scans and put on the right floor (floor rule now allows for the mast row looking over the 2.5 m boundary wall). No person is called an animal: a weak echo seen mostly from above is called unsure, because the ellipsoid body model falls 13 dB at 45 degrees look-down and no measured human echo from above was found. Open: 38 extra blobs per scan; a house-free test on the imager's own model gives 36 with two rows and 63 with three, so they come from imaging this antenna layout and a third row does not remove them; the next lever is the detector; walker 7 of 12; cat not found in any scan. Knee rows need 17 to 20 dB over 1 uW per tone (sweep; that limit is from TDRA's replaced V4.0 rules); walking routes give about 13 dB, and a 60 s stop per deep room reaches about 20 dB without a legal question (modelled, not simulated). Wall loss matches NIST within 1.4 dB (A6 done); the boundary wall's delay is measured from data to 0.2 mm (A10 partly met). Gates: 4 of 10 met (G0, G1, T2, T7).
- Mistakes, the pieces of the problem and who solved each: `docs/research/one-side/levers_2026-12-12.md`.
- Progress images for the paper: 120 renders from 10 to 12 Dec 2026 (every distinct version, in time order, from the main sessions and the helper agents), recovered from the session transcripts after a reboot wiped the scratchpad. Folder `results/figures/progress/`, list in `INDEX.md`, overview in `contact_sheet.png`; rerun `tools/recover_session_images.py` to rebuild.

## 21. Drone engineering deep dive (14 research reports)

Written on 10 December 2026 by 14 research agents, one per item of the checklist below. Each agent was asked to read full papers rather than search snippets, to pull ideas from fields far from drones, and to put numbers on everything for our vehicle. Each report ends with its own "Your call" list and sources. Some agents ran out of web-search budget near the end, and a few sources were read only in part; each report says which, and marks its own estimates as estimates. Treat every number marked "est." as something to check in simulation or on the bench.

### 21.0 The checklist

1. What "agile" means in numbers: push in every direction including diagonals, how fast the push can change direction, braking, rotation, precision.
2. Physics limits: mass, thrust-to-weight, gravity (up and down are not equal), drag, rotational inertia, size.
3. How it makes force: fixed, tilted or reversible propellers, ducted fans, gas jets, flapping, mixes; wasted thrust; reaction time.
4. Body: shape, where the mass sits, stiffness, drag, shell, balance with and without payload.
5. Energy: battery current and voltage drop, motor power per gram, heat, gas supply.
6. Sensing: position without GPS, what is around it, delay, update rate, dark, dust and smoke.
7. Thinking and control: computer placement, loop rates, 3D paths with diagonals, prediction, reacting to map errors, air effects near walls.
8. Link: radio through walls, delay, the preloaded plan as backup.
9. Payload: what to carry, where it sits, release, mass jump, safety for the person.
10. Survival: crashes, broken props, motor loss, wear.
11. Environment: heat, sand, glass, doors, stairs, rubble, smoke.
12. Safety and rules: kill switch, people nearby, battery fires, UAE flying law.
13. Making it: simulation, thrust stand, parts, spares, cost, time.
14. Measuring it: a test course and pass marks.

### 21.00 What the 14 reports say together

**Agility is how fast the push can change direction, not top speed.** Fighter, insect, bird, fish and sports research all measure it this way (21.1). A small quadrotor can push about 4 g in any direction, but needs about 110 to 210 ms to rotate before it can push sideways. Omnidirectional designs push any way at once but lose 60 to 85% of their lift and reach only 0.3 to 0.9 g in their weakest direction. Designs should be compared with an "agility card" (21.1): weakest-direction acceleration after 100 ms and at steady state, time to swing the push 90° and 180°, stopping distance from 10 and 33 m/s, corner time lost, and tracking error, all with the payload on.

**The recommended version 1 vehicle.** The reports agree on this shape:

| Part | Recommendation | Report |
|---|---|---|
| Size | 4.5 to 5-inch propellers, 0.65 to 0.8 kg, about 30 cm wide. 3.5-inch turns about 50 ms faster per 90° but depends on small-motor thrust nobody has measured for this use | 21.2, 21.4 |
| Thrust-to-weight | at least 4.5 to 4.8 with payload, plus about 15% extra for UAE heat | 21.2, 21.3, 21.11 |
| Layout | Quadrotor, mass flat at the centre (battery and payload not stacked above or below), short tube or box-section arms, motion sensor at the centre of gravity | 21.3, 21.4 |
| Protection | 10 to 15 g front bumper and joints that break on purpose. No full cage: cages weigh 26 to 32% of the vehicle and still fail above about 8 m/s | 21.4, 21.10 |
| Power | Six-cell racing LiPo sized for power, not energy (pack mass about peak power divided by 9 kW/kg: about 135 g for 0.5 kg, 285 g for 0.9 kg). Motors sized for the voltage late in the flight, when thrust can drop 15 to 25%. Thick hard-wired battery leads. Battery kept full and at a set temperature in the truck until launch | 21.5 |
| Control | INDI inner loop (it measures the real push every millisecond and corrects it) at 1 to 2 kHz, with a simple flatness-based controller on top; path computed on the trucks before launch; onboard replanning that always keeps a backup stopping path inside space its own sensors have confirmed | 21.7 |
| Sensing | Motion sensor plus a small mmWave radar as the core, because radar works in darkness, smoke and blank corridors. Position fixes from the trucks 5 to 10 times per second, each stamped with its measurement time; matching against the preloaded radar map. Lidar optional for clear air; a 0.9 g thermal camera optional to find the person | 21.6 |
| Link | 868 MHz narrow-band radio as the main link, 2.4 GHz as a second band carrying the same packets; the four trucks take turns sending so the signal crosses the fewest walls. If the link drops, keep flying the stored path for a limited time, slowing in steps | 21.8 |
| Payload, first flight | A 70 to 90 g talk-and-locate kit: two-way voice pod, a 4 g battery-free radar tag the trucks can find, whistle, dust mask. Water on a second flight. Never send ibuprofen-type painkillers (harmful in crush injury) | 21.9 |
| Handover | Brake to under 2 m/s, drop from 0.3 m or less, 1 to 1.5 m beside the person, into a soft shell | 21.9 |
| Speeds | 33 m/s only in open air outside. Indoors start with a 10 to 15 m/s cap. At most 3 m/s toward any wall inside the map's error band | 21.6, 21.10, 21.11 |

**Upgrade paths for version 2, to be decided by simulation.** Three ways to get force sideways without tilting:

- A 15° canted hexarotor gives a small instant sideways push (about 0.15 g) and keeps flying if one rotor fails. It costs about 5% more hover power and two more motors.
- CO₂ jet pods push in 2 to 5 ms, but they run dry after about one second of full push.
- Six to eight tilted rotors, laid out so any single rotor loss leaves full control.

The force report (21.3) found instant force matters only when the warning is shorter than about 250 ms, which is about 2.5 m at 10 m/s. The survival report (21.10) adds a second reason for six or more tilted rotors. A four-rotor vehicle that loses a rotor can only survive by spinning. Detecting the fault takes 30 to 130 ms, about the time before it tips over. Experiment D3 should count both things: how often a wrong map gives under 250 ms of warning, and how often a rotor failure ends the mission.

**Corrections to earlier sections of this file**

- **Agilicious is not freely available.** Its public repository holds documentation only; the code needs an access request to Zurich, under an academic, non-commercial licence (21.13). Section 8.6 still uses its published numbers as the reference design, but the software plan changes: a small Python 6-DoF model written by Abdulrahman, connected to ArduPilot's software-in-the-loop mode. Isaac Sim, Isaac Lab and Aerial Gym do not run on this PC (RTX 50-series, 8 GB, WSL2), and Flightmare and AirSim are no longer maintained (21.13). This replaces the simulator choices in D1 (section 10).
- **The 80 cm door.** With the map's 30 cm error plus 10 cm tracking error, no vehicle size fits (21.2, 21.7). The vehicle must measure door edges itself to about 5 cm; then about 8 m/s through a door is possible (21.7). Section 7's inflation step must use the onboard-corrected error near doors, not the radar map's error.
- **Down is weak.** A plain quadrotor pushes about 3.8 g up but only 1 g down (21.2). Diagonal moves that go down and sideways are its weakest; planning must know this.
- **Thrust stand.** Cheap load-cell boards read at most about 80 times per second, too slow to measure the 39 ms motor delay. Get the motor delay from motor-speed logs (bidirectional DShot) instead (21.13).
- **Water first was wrong.** Section 8.1's payload is replaced by the talk-and-locate kit above (21.9).
- **Rubble piles.** Voids inside collapsed rubble are about 0.26 to 1.46 m high and closed off, too small to fly into. The realistic target is a standing or partly collapsed building (21.11).

**Law before hardware (21.12).** UAE Federal Decree-Law 26/2022 licenses the design and manufacture of drones, not only flying them. Fines run from AED 100,000 to 2,000,000. The newest GCAA document the agent could read (Safety Decision 2026-03, Issue 03, 27 April 2026) still suspends drone flights. A home-built vehicle carrying goods cannot fly as recreational even after reopening. An outdoor campus demo needs an experimentation permit (CAR-UAEX) sponsored by ADU, plus a DMT permit in Abu Dhabi. The 868 MHz link also needs TDRA's drone (UAS) authorization because it transmits most of the time (21.8). Before buying parts: ask ADU's research office and the GCAA (P&R@gcaa.gov.ae) in writing whether building and indoor testing are allowed, and copy the University of Dubai's November 2025 campus permit route. Until then: simulation only, then indoor tests in a net at up to 5 m/s.

**Decisions waiting for Abdulrahman.** Each report's "Your call" list has the trade-offs. The biggest ones:

1. Size class: 3.5-inch or 4.5 to 5-inch (21.2, 21.4).
2. Version 2 sideways method: canted hexarotor, gas jets, six to eight tilted rotors, or none (21.3, 21.10).
3. Main sensor: radar or lidar (21.6).
4. Controller: flatness plus INDI first, MPC later, learned policy as research (21.7).
5. Payload mass cap and comms-first order (21.9).
6. Indoor speed cap and the design wall-hit speed (21.6, 21.10, 21.11).
7. Battery voltage-drop and temperature targets (21.5).
8. Permit route and publishing approach for the dual-use risk (21.12).

**Next steps in order**

1. Send the written questions to ADU and the GCAA.
2. Write the 6-DoF model and connect it to ArduPilot software-in-the-loop (21.13), then run D0 to D3.
3. Build the cardboard test course design from 21.14 on paper, so tests are ready when hardware is allowed.
4. Keep going on the mapping side (E1 onward), which needs no permits.

### 21.1 What agile means in numbers

#### Summary

Agility is not top speed. Fighter, insect, bird, fish and sports research all define it as how fast a body can change the direction and size of its push, over short, fixed time windows. For multirotors the standard tool is the feasible force set (all net forces the motors can make), and its key number is the worst-direction margin: the biggest push available in every direction, diagonals included. That number alone misleads, because a quadrotor has almost no sideways push until it rotates, which takes 110 to 210 ms. So I propose comparing designs with a time-stamped version, $a_{min}(\Delta t)$, plus force turn time, stopping distance and a corner deficit.

#### Findings

**1. Agility means short-time ability.** A NASA-funded fighter review (Valasek and Downing, 1993) defines agility as transient, not sustained, ability. It sorts metrics by time scale: instant, transient (1 to 3 s) and functional (10 to 20 s). Key metrics:

- time to roll 90° and stop inside a tolerance band;
- torsional agility: turn rate divided by that time (deg/s²);
- power onset: change in spare power divided by the time taken;
- combat cycle time, a 180° turn and back to the starting speed (F-16A 22.7 s, F-18A 43.7 s in simulation).

Three lessons carry over: window averages beat peaks; results depend on capture rules and inputs (a 20% smaller stick input raised the 180° roll time by 32.9%); and no single metric was enough.

**2. The feasible force set.** Each rotor $i$ pushes along a fixed axis $u_i$ with thrust $0\le\mu_i\le\mu_{max}$. These make up an allocation matrix $A=[A_f;A_\tau]$. The forces that need zero net torque (Elshaar and Lynch, 2026) form the set

$$\mathcal{F}_0=\{A_f\mu \;:\; A_\tau\mu=0,\ 0\le\mu_i\le\mu_{max}\}.$$

It is a convex polytope (a solid with flat faces). Its margin around the hover point $c$ is the radius of the biggest ball inside it:

$$r(c)=\min_{\hat n}\big(h(\hat n)-\hat n^\top c\big),\qquad h(\hat n)=\max_{f\in\mathcal{F}_0}\hat n^\top f.$$

$h$ (the support function) is how far the set reaches along $\hat n$. Perin et al. (2024) add an outer radius (the best direction) next to this inner radius (the worst); the two can differ by 2 times.

For designs with installed thrust 5 times the weight, I solved one linear program per direction (scipy, 800 directions) for the largest net acceleration exactly along it, without body rotation:

| Design | Up | Sideways (worst / best) | Up-left 45° | Worst direction | Thrust usable upward |
|---|---|---|---|---|---|
| Quadrotor, no rotation | 4.0 g | 0 / 0 | 0 | 0 | 100% |
| Quadrotor after rotating | 4.0 g | 4.9 g (78° tilt) | 4.2 g | 4.0 g | 100% |
| Hexarotor, rotors canted 20° | 3.7 g | 0.18 / 0.36 g | 0.31 g | 0.18 g | 94% |
| Hexarotor, canted 45° | 2.5 g | 0.50 / 1.00 g | 1.41 g | 0.45 g | 71% |
| 8 reversible rotors, cube corners | 0.94 g | 1.55 / 2.29 g | 0.92 g | 0.86 g | 39% |
| Same, reverse thrust 50% | 0.32 g | 0.40 / 1.62 g | 0.43 g | 0.27 g | 26% |
| Cube, 12 one-way jets, face down | cannot hover | | | | 17% |
| Same cube, corner down | 0.44 g | 0.31 / 0.63 g | 0.27 g | 0.26 g | 29% |

Canting (tilting rotors sideways by a fixed angle) buys small sideways pushes at a $\cos$ cost in lift. Diagonals differ from the main axes by up to 2 times. Omnidirectional layouts waste most thrust because rotors cancel each other (the 8-rotor geometry is my own, not ETH's). There is also a ceiling: even with installed thrust 6 times the weight, the best fixed hexarotor guarantees only about 0.82 g in every direction (Elshaar and Lynch).

**3. Ellipsoids can lie.** Manipulability ellipsoids, from robot-arm theory, use singular values (a matrix's strongest and weakest gains) to rate how evenly a machine pushes. Elshaar and Lynch found a hexarotor that was perfectly even by this measure (condition number 1.0) but had a real force margin of 0.023, against 0.816 for the best design. The ellipsoid ignores actuator limits; use the polytope.

**4. Response time.** Agilicious has a motor time constant of 39.1 ms and a command-to-force delay of 35 ms, measured on a load cell (Foehn et al., 2022). A quadrotor gets sideways push only by rotating its body. I simulated rest-to-rest rotation with a torque limit, motor lag and delay:

- Agilicious-class (about 650 rad/s², from Sun et al.'s data): swinging the force 88° and holding it takes 173 ms; a 157° reversal takes 207 ms.
- Our small 0.45 kg design (my estimates: 1,100 rad/s², 25 ms motor lag, 10 ms delay): 112 ms and 137 ms.

Rotation time scales as $t\propto\sqrt{L/\Lambda}$, where $L$ is arm length and $\Lambda$ is the thrust-to-weight ratio, because inertia grows with $mL^2$ and torque with $TL$.

$a_{min}(\Delta t)$ is the worst-direction acceleration reachable within $\Delta t$ of a command, from hover (my simulations; the last two columns assume 25 ms motor lag and a 1 g jet set):

| $\Delta t$ | Agilicious-class | Small quad, empty | Small quad + 0.2 kg | 8 reversible rotors | Cold-gas jets, 1 g |
|---|---|---|---|---|---|
| 50 ms | 0 g | 0.10 g | 0.07 g | about 0.7 g | 1 g |
| 100 ms | 0.19 g | 0.90 g | 0.69 g | 0.86 g | 1 g |
| 150 ms | 0.81 g | 4.0 g | 1.0 g | 0.86 g | 1 g |

A quadrotor's weakest directions are down-and-sideways diagonals (95° to 155° from straight up): gravity alone doesn't give them and the body must roll far.

**5. Braking, corners, top speed.** Stopping distance from the command is $d=v\,t_r+v^2/(2a)$, with $t_r$ the delay plus force turn time. From 10 m/s it is 2.8 to 2.9 m for the quadrotors, 2.4 m with 1 g jets braking during the rotation, and 5.5 m for a 1 g omnidirectional design. From 33 m/s the quadrotors need 18 to 21 m. Corner speed is $v=\sqrt{a_{lat}R}$: a door turn with $R=0.5$ m at 3.3 g allows 4 m/s. On an example 40 m indoor route with 5 corners taken at 5 m/s:

- 4.9 g: 3.5 s, or 3.9 s if each speed-up-to-brake switch costs 60 ms of rotation (my estimate);
- 3.3 g: 4.5 s;
- 1 g (no rotation losses): 6.2 s.

Capping top speed at 15 m/s instead of 33 m/s added under 1% (10 m legs only reach about 19 m/s).

**6. Path-following precision.** The best published tracking error is 0.10 m (root mean square, averaged over trajectories) at up to 19.4 m/s and 3.8 g, and 0.024 m on a hairpin at 7.7 m/s (Sun et al., 2022, motion capture). Without the fast inner-loop controller (INDI) it rose to 0.47 m.

**7. Jerk** (rate of change of acceleration): about $\Lambda g/\tau_m\approx1{,}160$ m/s³ for thrust size, and $a\omega\approx785$ m/s³ for direction at 4 g and 20 rad/s.

#### Cross-field ideas

- **Fly saccades.** Fruit flies keep their force fixed in the body and turn by banking: 93° in 49 ms, with turn size set by torque size (Muijres et al., 2015). The most agile flyer works like a quadrotor with tiny inertia, so rotation time is the lever.
- **Hummingbirds.** In Anna's hummingbirds, 69% of turns were stop-pivot-go "pitch-roll turns", 133° in 0.47 s (Segre et al., 2015). Their best predictor of agility was burst lifting capacity, not body mass. Copy the test: add weights until the vehicle can't climb.
- **Fish escapes.** Escape guidelines score distance covered in a fixed time window, with at least 5 frames per event (Roche et al., 2023). Response delay is 5 to 20 ms. Turn rate falls with size (about 5,500°/s at 5 cm, 1,500°/s at 25 cm), matching the $\sqrt{L}$ trend above.
- **Sprinters.** Total time on the 505 test (sprint, 180° turn, sprint back) mostly measures straight speed. Subtracting the 10 m sprint time changed athlete rankings in over 88% of cases (Nimphius et al., 2018). The lowest speed reached in the turn predicted total time best.

#### What this means for our vehicle

1. **Agility card** (with payload, from hover):
   - $a_{min}(100\text{ ms})$ and $a_{min}(\infty)$ over 26 directions (cube faces, edges, corners);
   - $t_{90}$ and $t_{180}$, the time to swing the net force 90° or 180° and hold it within ±5° and 90% of its size;
   - stopping distance from 10 and 33 m/s;
   - corner deficit $D=t_{course}-t_{straight}$ on a fixed door-gate course;
   - tracking error, root mean square and maximum, at 5, 10 and 15 m/s.
2. **Bench tests:**
   - motor thrust stand at 1 kHz or more (up-steps, down-steps, zero-crossing for reversible rotors);
   - 6-axis load cell commanding all 26 directions, giving the real polytope;
   - gimbal rig for $t_{90}$;
   - loaded climb test.
3. **Flight tests,** with motion capture at 300 Hz or more and a 1 kHz IMU (motion sensor):
   - step pushes in all 26 directions;
   - stop tests;
   - a "drone 505";
   - a 0.8 m door slalom.

   Score everything over fixed windows (50, 100, 200 ms) and log the controller version.
4. **Design numbers.** A 200 g payload drops thrust-to-weight from 5 to 3.46 on a 0.45 kg vehicle and to 3.0 on 0.30 kg. Aim for a loaded ratio of at least 3.5, arms of 0.09 m or less and motor lag of 25 ms or less, which gives $t_{90}$ of 110 to 130 ms.
5. **Hybrid option.** Cold-gas jets giving 1 g on 0.6 kg burn 9 to 12 g of gas per second ($\dot m=F/(I_{sp}g_0)$). Ten 0.1 s kicks cost about 10 g and fill the 0 to 100 ms gap.

#### Your call

1. **Planned moves or surprises?** With a preloaded path, $a_{min}(\infty)$ dominates and a plain small quadrotor wins. If map errors are common, $a_{min}(100\text{ ms})$ matters: pay for jets or smaller size. The trade-off is mass and complexity.
2. **Main layout.** I recommend a small quadrotor-type airframe over an omnidirectional one. Omnidirectional designs lose 60 to 85% of lift for 0.3 to 0.9 g worst-direction pushes. The trade-off is no instant sideways push.
3. **Payload.** Carrying 100 g instead of 200 g raises loaded thrust-to-weight from 3.46 to 4.09 and saves about 0.3 s on the example route. The trade-off is less water.
4. **Speed target.** Treat 33 m/s as outdoor-only and spend weight on acceleration. The trade-off is a slower outdoor approach.
5. **Precision spec.** I propose 5 cm mean and 15 cm maximum error at 8 m/s or less. That needs external tracking (trucks), since onboard sensing drifts.

#### Open questions

- How fast do reversible rotors cross zero thrust? The O7+ paper only calls it a "singularity".
- Do sub-millisecond valves still give force rise under 5 ms with tubing included?
- How do walls, rotor wash and dust reshape the measured polytope?
- What are the real time constants of 2 to 3.5 inch motors under load?
- How often will the map be wrong? That sets the weight of $a_{min}(100\text{ ms})$.

#### Sources

- Valasek, Downing (1993). An investigation of fighter aircraft agility. https://ntrs.nasa.gov/api/citations/19940014975/downloads/19940014975.pdf
- Elshaar, Lynch (2026). Design optimization of fixed-configuration fully actuated multirotors. https://arxiv.org/abs/2612.01240
- Perin et al. (2024). Star-shaped Tilted Hexarotor Maneuverability. https://arxiv.org/abs/2408.12294
- Foehn et al. (2022). Agilicious. https://arxiv.org/abs/2307.06100
- Sun et al. (2022). NMPC vs differential-flatness control for agile quadrotor flight. https://arxiv.org/abs/2109.01365
- Hamandi et al. (2020). Omni-Plus-Seven (O7+). https://ris.utwente.nl/ws/files/250005031/Hamandi_2020_Omni_plus_seven_o_an_omnidirectiona.pdf
- Muijres et al. (2015). Body saccades of Drosophila are stereotyped banked turns. https://cob.silverchair.com/jeb/article-pdf/218/6/864/2166639/jeb114280.pdf
- Segre et al. (2015). Burst muscle performance predicts hummingbird speed, acceleration and turning. https://elifesciences.org/articles/11159
- Roche, Tytell, Domenici (2023). Kinematics and behaviour in fish escape responses. https://iris.cnr.it/retrieve/41795570-7d89-4caf-943a-9639d3667fd0/jeb245686.pdf
- Nimphius et al. (2018). Change of Direction and Agility Tests. https://dxpprod.nsca.com/contentassets/adc4a284b84f4b998257155a47d0dcc3/change_of_direction_and_agility_tests__challenging.4.pdf

### 21.2 Physics limits and how size changes them

#### Summary

Agility is set by three numbers: the thrust-to-weight ratio $n$ (maximum thrust divided by weight), which sets speeding up and braking; the torque-to-inertia ratio, which sets how fast the vehicle can swing its thrust to a new direction; and the delay from sensing to force. Shrinking a vehicle at the same $n$ makes it rotate faster but not brake harder, and a fixed 150 g payload plus electronics pulls $n$ down quickly below about 3.5 inch propellers. A sweep calibrated on Agilicious puts the best size at 4.5 to 5 inch propellers, 0.65 to 0.8 kg all-up, $n \approx 4.7$ to 4.8 loaded and about 30 cm wide, with indoor time within about 6% of the best anywhere from 3.5 to 6 inch. Gravity makes a plain quadrotor almost four times stronger going up (3.8 g) than going down (1 g), and the 80 cm door is limited by map and tracking error, not by physics.

#### Findings

**1. The basic scaling laws.** Take a vehicle and scale every length by $L$. Mass grows as $L^3$. Moment of inertia (resistance to being spun, mass times distance squared) grows as $L^5$. Rotor thrust grows as $\omega^2 L^4$, where $\omega$ is rotor spin rate (Kumar and Michael, 2012). So:

$$a \propto \frac{\omega^2 L^4}{L^3} = \omega^2 L, \qquad \alpha \propto \frac{\omega^2 L^4 \cdot L}{L^5} = \omega^2$$

Here $a$ is linear acceleration and $\alpha$ is angular acceleration. If the blade tip speed stays the same at every size ("Mach scaling"), $\omega \propto 1/L$, so $a \propto 1/L$ and $\alpha \propto 1/L^2$. If small rotors spin relatively slower ("Froude scaling", $\omega \propto 1/\sqrt{L}$), $a$ stays the same and $\alpha \propto 1/L$. The real case sits between the two. Written with $n$:

$$\alpha \approx \frac{T\,l}{I} \propto \frac{n\,g}{L}, \qquad t_\theta = 2\sqrt{\theta/\alpha}$$

where $l$ is the arm length and $t_\theta$ the fastest time to rotate by angle $\theta$ (full torque, then full counter-torque). Small things turn faster because torque falls as $L^4$ while inertia falls as $L^5$.

**2. Real data breaks the law when the small vehicle is weak.** From published parameters (my calculation):

| Vehicle | Mass | Inertia $I_{xx}$ | $n$ | $\alpha_{max}$ | 90° turn + motor lag |
|---|---|---|---|---|---|
| UZH race quad (Foehn 2021) | 0.8 kg | $1.0\times10^{-3}$ kg m² | about 4 | about 1,700 rad/s² | 61 ms + 39 ms |
| Crazyflie 2.x, brushed (Eschmann 2024) | 27 g | $1.4\times10^{-5}$ kg m² | 1.97 | about 600 rad/s² | 102 ms + 72 ms |

The scaling law says the Crazyflie, about 3.3 times smaller, should rotate 3 to 10 times faster. It rotates about 3 times slower, because its $n$ is half and its brushed motors are slow. The motor time constant (time to cover 63% of a commanded speed change) was 39 ms on Agilicious, 72 ms on the 27 g Crazyflie and 65 ms on a 3.35 kg quadrotor. In theory it shrinks with rotor radius (estimate: $\tau_m \approx J_p\,\omega / 2Q \propto R$ at fixed tip speed), but only when the motor has torque to spare.

**3. Tip speed, not size, makes small drones weak.** Disk loading is thrust divided by rotor disk area. Agilicious makes 38 N over four 5.1 inch disks, about 720 N/m². The Crazyflie 2.1 Brushless makes 120 g of thrust on 55 mm propellers, about 124 N/m². Their no-load tip speeds (motor KV times battery voltage, my estimate) are about 241 and 107 m/s, and the squared ratio (5.1) matches the disk-loading ratio (5.8). Small drones run slow tips on a one-cell battery for long, quiet flights, which is a design choice we can change at a cost in efficiency and noise.

**4. Small rotors waste more power (Reynolds losses).** The Reynolds number, $Re = V c / \nu$ (blade speed times blade width over air viscosity), compares the air's inertia to its stickiness. The figure of merit (FM) compares a rotor's real hover power with the ideal from momentum theory:

$$P_{ideal} = \frac{T^{3/2}}{\sqrt{2\rho A}}, \qquad FM = \frac{P_{ideal}}{P_{real}}$$

The MICOR micro rotor at tip $Re \approx 25{,}000$ reached a best FM of 0.42. About 45% of its losses were blade friction (profile drag), against about 30% on full-size helicopters, and blade twist gained only about 2% instead of up to 10% (Bohorquez et al., 2003). An Agilicious motor makes 9.5 N for an ideal 163 W but draws about 400 W, an overall 0.41 including motor losses (my calculation). At racing tip speeds, 3 to 6 inch propellers run at $Re \approx 80{,}000$ to $170{,}000$ (estimate), so the penalty is mild; below about 2 inch ($Re < 30{,}000$) it grows, and fancy blade twist will not buy it back. On a 10 s mission the cost is extra motor and battery mass, not range.

**5. Animals: force per motor mass does not improve with size.** Across flying birds, bats, insects, electric motors and jet engines, maximum force is about $55\,M^{0.999}$ N, a mean of 57 N per kg of motor; rotary electric motors follow a slope of 1.08 (Marden and Allen, 2002). With about 30% of body mass in flight muscle and wings, that caps animals near $n \approx 1.7$. Bumblebees lift to $n \approx 1.5$ (Buchwald and Dudley, 2010), and Anna's hummingbirds reach about 2.3 in bead-lifting tests (5.9 g of beads on 4.6 g birds; Segre et al., 2015). Agilicious's motors, propellers and speed controllers give 262 N/kg, or 110 N/kg with the battery, hence $n = 5$. Drones already beat animals at straight-line acceleration (a hummingbird's best horizontal acceleration was 0.64 g); animals win at turning.

**6. Gravity makes directions unequal.** For a vehicle that can point thrust anywhere, the best acceleration along a unit direction $\hat u$ (with $u_z$ its upward part) is:

$$a(\hat u) = g\left(-u_z + \sqrt{u_z^2 + n^2 - 1}\right)$$

| Direction ($n = 4.8$) | Plain quadrotor | Thrust can point down |
|---|---|---|
| Straight up | 3.8 g | 3.8 g |
| Up-and-left 45° | 4.0 g | 4.0 g |
| Sideways | 4.7 g | 4.7 g |
| Down-and-left 45° | 1.41 g (any $n$, no flip) | 5.5 g |
| Straight down | 1.0 g (cut thrust) | 5.8 g |

Stopping a climb at 5 m/s takes 1.27 m (1 g). Stopping a descent takes 0.34 m (3.8 g). Flipping over to push down costs about 160 ms on our design (estimate). The Froude number $v^2/(gL)$ shows when gravity matters: about 8 at 5 m/s indoors, about 370 at 33 m/s outdoors.

**7. Delay sets centimetre accuracy.** Before a correction starts, an unplanned acceleration $a$ acting for delay $t$ moves the vehicle $e = \tfrac{1}{2} a t^2$. At 40 ms this is 0.8 cm at 1 g. At 120 ms it is 7 cm at 1 g and 21 cm at 3 g, and at 10 m/s the vehicle has flown 1.2 m before it reacts.

**8. Size sweep for our mission** (Python, my estimate). Mass $m = m_p + m_{av} + k_3 D^3 + k_2 D^2$ (frame and motors scale with volume, battery with power), thrust $T = 720\,\pi D^2$ N ($D$ = propeller diameter in metres), constants fitted to Agilicious minus its 154 g computer, payload 150 g at the centre, electronics 60 g, and an indoor path of 30 m with three 90° corners of 0.5 m radius.

| Prop | Mass | Payload share | $n$ | $\alpha$ (rad/s²) | 90° re-point | Width | Margin per side (80 cm door) | Indoor time |
|---|---|---|---|---|---|---|---|---|
| 2.5" | 307 g | 49% | 3.0 | 610 | 120 ms | 16 cm | 32 cm | 4.19 s |
| 3" | 362 g | 41% | 3.7 | 840 | 109 ms | 19 cm | 30 cm | 3.76 s |
| 4" | 524 g | 29% | 4.5 | 1,000 | 110 ms | 25 cm | 28 cm | 3.41 s |
| 5" | 771 g | 19% | 4.8 | 880 | 123 ms | 31 cm | 25 cm | 3.35 s |
| 6" | 1,119 g | 13% | 4.8 | 700 | 140 ms | 37 cm | 22 cm | 3.42 s |

Rotation speed peaks near 4 inch: below that, the fixed load cuts $n$ faster than shrinking helps. If small motors cannot keep racing tip speeds (disk loading falling like the Crazyflie's), a 3 inch vehicle drops to $n \approx 1.5$ and fails. With 160 g of electronics, the best size moves to 5 to 6 inch and $n$ falls to about 4.3 to 4.4. A check on the timing model: Foehn's planned lap time fell from 7.14 s at $n = 2.5$ to 5.81 s at $n = 3.6$, a power of $-0.57$, close to the $t \propto a^{-1/2}$ that point-mass timing predicts.

#### Cross-field ideas

1. **Mass budget from animal motors** (Marden and Allen, 2002). If thrust per kg of propulsion does not depend on size, then $n = (\text{specific thrust} \times \text{propulsion share})/g$. At 110 N/kg, $n = 4.8$ needs 43% of the mass in motors, propellers and battery; with about 12% frame and 10% wiring, the fixed load can be 35%, so 210 g of payload and electronics means about 0.6 kg all-up. No geometry is used, yet it lands near the sweep.
2. **Closed-form best size** (from Kumar and Michael's scaling). With $T \propto D^2$ and mass $\propto D^3$, $n$ peaks when payload plus electronics is one third of total mass.
3. **Hummingbirds: reserve beats size** (Segre et al., 2015). Within a species, body mass predicted none of the manoeuvring measures. Burst muscle capacity predicted most of them, including faster turns. For us: spend grams on force reserve, not on shrinking.
4. **Insect timing as a benchmark** (Hsiao et al., 2025; Muijres et al., 2014). Fruit flies start an escape within about 43 ms, close to Swift's 40 ms, and insects roll 45° in about 40 ms. The race quad's rotation alone takes 43 ms for 45°, but motor lag adds 39 ms, so our gap to insects is actuator lag, not body size. The 750 mg MIT robot turns at 2,030°/s yet accelerates sideways at only 1.2 g and carries nothing.

#### What this means for our vehicle

- **Baseline:** quadrotor with 4.5 to 5 inch propellers, 0.65 to 0.8 kg all-up, 150 g payload, electronics kept to 60 to 80 g. Expected $n \approx 4.7$ to 4.8, sideways acceleration about 4.6 g, width 28 to 31 cm, about 25 cm of clearance per side in an 80 cm door. With the plan's 30 cm map error plus 10 cm tracking error, no size fits; door edges must be measured on board at close range.
- **Payload mounting:** keep the pouch rigid and within 3 to 4 cm of the centre of mass. Hanging 150 g 10 cm below adds about $1.5\times10^{-3}$ kg m², roughly doubling roll inertia and halving $\alpha$ (estimate).
- **Path planner limits:** use unequal vertical limits, +3.8 g up and -1 g down, and in stairwells start braking a climb about four times earlier than a descent.
- **Delay budget:** keep sensing-to-force delay at or under 40 to 50 ms if we want centimetre tracking. Motor lag (39 ms) is already most of it.
- **Small option:** if a thrust stand shows 3 inch motors can reach about 700 N/m² with payload, a 360 g vehicle gives 30 cm of clearance per side for about 12% more indoor time.

#### Your call

1. **Size class.** 3 inch: most door clearance, but depends on unproven small-motor thrust. 4.5 to 5 inch: best agility, proven parts. 6 inch: more headroom for heavy compute, less clearance.
2. **Payload mass.** Against an empty vehicle, the best achievable indoor time grows by about 14% with 100 g, 18% with 150 g and 21% with 200 g. A 5 inch vehicle built for 150 g has $n$ of 5.2, 4.8 and 4.5 at those loads.
3. **Electronics budget.** Lean (60 g) gives $n = 4.8$ and 3.35 s at 5 inch. A Jetson-class computer (160 g) gives $n = 4.3$ and 3.56 s.
4. **Downward authority.** Accept 1 g down and plan around it, or pay for reversible or tilted thrust (extra mass and cosine losses) to get about 5 g down.

#### Open questions

- What disk loading do 2.5 to 3.5 inch brushless motors really reach while lifting 150 g? Only a thrust stand will tell.
- How much static thrust is lost at 33 m/s for each propeller size? The sweep ignores it.
- What are the real inertia and motor time constant of our build? Measure with a swing test and a load cell.
- How do walls and door frames disturb the rotor wake at 25 cm clearance?

#### Sources

- Kumar and Michael (2012), Opportunities and Challenges with Autonomous Micro Aerial Vehicles, IJRR. https://scispace.com/pdf/opportunities-and-challenges-with-autonomous-micro-aerial-2vx2g2kb0m.pdf
- Marden and Allen (2002), Molecules, muscles, and machines: Universal performance characteristics of motors, PNAS. https://pmc.ncbi.nlm.nih.gov/articles/PMC123619/
- Segre et al. (2015), Burst muscle performance predicts the speed, acceleration, and turning performance of Anna's hummingbirds, eLife. https://elifesciences.org/articles/11159
- Buchwald and Dudley (2010), Limits to vertical force and power production in bumblebees, J. Exp. Biol. https://repository.si.edu/server/api/core/bitstreams/0012ae53-7960-4bc0-8b26-71ab50758850/content
- Bohorquez et al. (2003), design and hover performance of the MICOR coaxial micro rotorcraft. https://sites.utexas.edu/sirohi/files/2017/07/004_bohorquez_03_jimss.pdf
- Foehn et al. (2022), Agilicious: Open-Source and Open-Hardware Agile Quadrotor for Vision-Based Flight, Science Robotics. https://arxiv.org/abs/2307.06100
- Foehn, Romero and Scaramuzza (2021), Time-Optimal Planning for Quadrotor Waypoint Flight, Science Robotics. https://arxiv.org/abs/2108.04537
- Eschmann, Albani and Loianno (2024), Data-Driven System Identification of Quadrotors Subject to Motor Delays. https://arxiv.org/abs/2404.07837
- Hsiao et al. (2025), Aerobatic maneuvers in insect-scale flapping-wing aerial robots via deep-learned robust tube model predictive control. https://arxiv.org/abs/2508.03043
- Muijres et al. (2014), Flies Evade Looming Targets by Executing Rapid Visually Directed Banked Turns, Science, supplementary materials. https://core.ac.uk/download/216295762.pdf
- Bitcraze, Crazyflie 2.1 Brushless datasheet. https://cdn.robotshop.com/media/B/BCZ/RB-Bcz-25/pdf/crazyflie_2_1_brushless-datasheet.pdf

### 21.3 How it makes force

**Comparison of all options.** TWR is thrust-to-weight ratio (most thrust divided by weight). "Command to force" is the time from a command until the force is there. (est.) marks my estimates. No source measured noise, so that column is a guess.

| Option | Thrust per weight | Command to force | Push directions | Efficiency, waste | Noise (est.) | Size | Maturity | Cost (est.) |
|---|---|---|---|---|---|---|---|---|
| Quadrotor (4 fixed parallel props) | 4 to 5 with load (Agilicious 5, Swift 4.1) | 39 ms along body axis; 75 to 100 ms to 1 g sideways, since it must tilt (my sim) | Body axis, one way. Down: cut thrust (1 g max) or flip | Best | Baseline | Smallest | Very high | Low |
| Fixed canted hexarotor | Same motors, 2 more | About 27 ms to half force | Sideways without tilt about $0.58\,W\tan\alpha$: 0.15 g at 15°, 0.33 g at 30°. No push down | Hover power +5% (15°), +24% (30°), +68% (45°) | Baseline | Wider | Lab | Low to medium |
| Actively tilting rotors | ETH robot: hovers at 5,800 of 8,800 rpm | Servo-limited: 10 g servo 900°/s unloaded, about 70% loaded; 30° tilt about 50 ms (est.) | All directions | Near quad when aligned | Baseline | Bulky joints | Lab, flown at 0.6 m/s | High |
| Reversible props, 3D-mode ESC | Reverse about half of forward with normal props | About 50 ms each way plus random dead zone; full reversal 150 to 240 ms (est.) | Both ways on axis | Control fails near zero speed | Baseline | As quad | Parts on sale | Low |
| Omnidirectional fixed rotors (Omnicopter 8 reversible; O7+ 7 one-way) | Low in any one direction | Slow (150 ms+) when a rotor must reverse | Any direction, any attitude | Maximum-reach hexrotor needs 9x the hover effort of an aligned one | Higher | Cube, large | Lab | Medium to high |
| Ducted fan, EDF | Duct ideal 1.26x thrust per watt; 50 mm EDF needs 2x the power of a 5-inch prop | Motor lag | As props | Duct mass, side drag at speed | Higher | Compact | Parts on sale | Low to medium |
| Variable pitch | MIT: 541 g, over 2:1, about ±3 N per rotor | Pitch servo 900°/s; 180° flip under 0.4 s | Both ways, fast | Hardware 13 to 15% of mass | Higher | Taller hubs | Lab, RC helicopter parts | Medium to high |
| Cold-gas jets | About 9 N needed for 1 g at 0.9 kg; satellite units give up to 3.6 N | Valve about 1 ms; force in 2 to 5 ms | Any, one nozzle per direction | 10 to 15 g gas per second of 1 g push | Loud hiss | 40 to 70 g (est.) | Space high, drones low | Low to medium |
| Flapping wings (MIT insect robot) | 750 mg, carries nothing | Force change in 3 ms | Tilts body | Powered by cable | Quiet | 4 cm | Lab | Not for us |
| RC turbojet | 158 to 220 N; idle 4% of max | Slow (tested at 0.05 to 0.5 Hz) | One way | Fuel, heat, fire | Very loud | Large | Hobby | High |
| Hybrid: quad + gas pods | Quad TWR | 2 to 5 ms sideways | All | Gas only for dodges | Hiss | +40 to 70 g (est.) | Prototype | Medium |

#### Summary

No single way of making force wins. Propellers give the most force per gram and per watt, but every propeller design is slow to change the *direction* of force: a quadrotor needs 75 to 100 ms to tilt into a 1 g sideways push, and a reversing propeller needs 150 to 240 ms. Cold-gas jets push in 2 to 5 ms but run dry after about one second of full push. My dodge model shows the instant push matters only for short warnings: in 100 ms an instant 1 g push moves the vehicle 4.9 cm sideways against 0.7 cm for a tilting quadrotor, but a quadrotor tilting to 2 g catches up by 300 ms (44 cm each). I recommend a high-thrust, low-inertia quadrotor for version 1, with a 15° canted hexarotor and CO2 jet pods as upgrade paths, chosen by how often the doorway simulation gives under about 250 ms of warning.

#### Findings

**1. Two clocks.** A propeller changes thrust size with the motor time constant (time to reach 63% of a step: 39 ms for Agilicious). Direction is slower because a quadrotor turns its whole body, at angular acceleration $\ddot\phi = \tau/I$ (torque over inertia). For a 0.9 kg 5-inch quad ($I \approx 0.0025$ kg m², est.) that is about 590 rad/s², so 45° takes about 73 ms before motor lag. Fruit flies reach 3000 rad/s² (Hsiao 2025). In my simulation (TWR 4.5, 39 ms lag), sideways push reached half of 1 g at 75 ms and 90% near 100 ms.

**2. Dodge physics sets what "fast" is worth.** A push $a$ starting after delay $t_d$ moves the vehicle

$$d = \tfrac{1}{2}\,a\,(t - t_d)^2$$

| Side shift after | 100 ms | 200 ms | 300 ms |
|---|---|---|---|
| Cold-gas jet, 1 g | 4.6 cm | 19.1 cm | 43.3 cm |
| Quad tilting to 1 g | 0.7 cm | 8.8 cm | 26.3 cm |
| Quad tilting to 2 g | 1.0 cm | 14.1 cm | 44.3 cm |
| Canted hex 30°, no tilt | 0.8 cm | 4.5 cm | 11.3 cm |

At 10 m/s, 300 ms is 3 m. With 3 m of warning, jets add almost nothing; inside 2 m they can double the dodge.

**3. Canted rotors: early force, hard ceiling.** Cant angle $\alpha$ costs hover power, since induced power grows as thrust to the 3/2 power:

$$\frac{P_{\text{cant}}}{P_0} = \left(\frac{1}{\cos\alpha}\right)^{3/2}$$

Using a linear program (an optimiser over the six thrusts) on a flat hexarotor with alternating cant, I found the largest sideways force at constant height, without turning, is about $0.58\,W\tan\alpha$. The odd detail: more motor power does not raise it, because rotors on one side hit zero thrust first. Six rotors is the minimum for force in any direction without turning; seven one-way rotors for any direction at any attitude (Elshaar 2026). In that review, giving up 20% of reach cut hover effort by 55.8%.

**4. Reversal passes a dead spot.** Thrust is $T = c\,\omega|\omega|$ for rotor speed $\omega$, so

$$\dot T = 2c\,|\omega|\,\dot\omega$$

Near zero speed the motor can barely change thrust. Ali et al. (2026) prove a straight-line zero crossing needs infinite motor torque; in their test it tripled thrust error. Their rule: shape reversals like $\sin^3$ or $\sin^5$. On a racing quad with 3D-mode ESCs (ESC: motor speed controller), AcroRL measured about 50 ms time constants, a random dead zone, and twice the thrust forward as in reverse. The flip side, from ETH's published motor numbers: thrust changes fastest near half of top speed (4,400 of 8,800 rpm), and only 11% as fast at 500 rpm. TWR 4 hovers at exactly half speed, so TWR 3 to 5 puts hover at the most responsive point.

**5. Variable pitch reverses fast, at a price.** MIT's variable-pitch quad flipped 180° in under 0.4 s and overshot 1% when braking, against 60% in fixed-pitch mode (Cutler and How 2015). Pitch hardware was 13% of mass (15% on IISc's 626 g Heliquad). Cambered blades are poor in reverse: Heliquad needed 0.23 N·m for 315 g reverse thrust, against 0.052 N·m forward.

**6. Tilting-arm robots are built for precision.** Their designers place them near 1 m/s and 2 m/s², against 20 m/s and 49 m/s² for racing drones (Cuniato 2025).

**7. Jets: instant, small tank.** Gas for a velocity change $\Delta v$:

$$m_{\text{gas}} = \frac{m\,\Delta v}{g_0\,I_{sp}}$$

$I_{sp}$ (specific impulse, push per unit propellant) is 40 to 110 s for cold gas (NASA). A 2 m/s dodge at 0.9 kg needs about 3 g of gas. A 12 g CO2 cartridge (about 7 N·s at 60 s) gives about 4 dodges or one second of 1 g. Hovering 10 s on gas burns 100 g at 0.6 kg.

**8. Others.** Ideal hover power is $P = T^{3/2}/\sqrt{2\rho A}$ for disc area $A$, so for 5 N a 50 mm EDF needs 126 W against 63 W for a 5.1-inch prop (my calculation). Turbojets are slow and unsafe indoors.

#### Cross-field ideas

1. **Ships keep thrusters biased.** Dynamic-positioning allocators penalise swivelling and flipping thrusters and use a "biasing mode" (Gezer and Skjetne 2025); ETH sets rotor rest speed above hover for faster response (Cuniato 2025). For us: set a rotor speed floor during agile phases.
2. **Insects bank, they do not slide.** Flies escape with banked turns (Muijres 2014), turning 45° in 40 ms by changing force between wingbeats 5 ms apart (Hsiao 2025); their muscle oscillates on its own beyond the roughly 100 Hz nerve limit (Gau 2023). For us: invest first in low inertia and fast motor control.
3. **Harrier jets steal engine air.** Its reaction jets use about 33% of the available engine air in hover, up to 94% at peaks, and that air cuts lift (NASA TM-104021); jets turn it, nozzles move it. Checked and partly rejected: for us a jet's torque saves only about 30 ms (est.), so pushing sideways directly is the better use of gas.
4. **Spacecraft thrusters.** Cold gas is used for simplicity, safety and about 1 ms valves (NASA); full control from one-way jets needs at least 7. Our props handle lift and turning, so 4 sideways nozzles aimed through the centre of mass are enough.
5. **Helicopter collective pitch.** Heliquad copies it; Cutler and How's rule: hold rotor speed high, steer with blade pitch.

#### What this means for our vehicle

- **Version 1:** quadrotor, TWR at least 4.5 with 200 g payload (about 40 N at 0.9 kg).
- **Turn faster:** mass at the centre, short stiff arms, light props; target over 600 rad/s² (est.) and a motor time constant of 30 ms or less with RPM-controlled ESCs.
- **Upgrade A:** 15° canted hexarotor: 0.15 g instant sideways for 5% hover power and about 70 g (est.). For centimetre tracking, not dodges.
- **Upgrade B:** CO2 pod, 4 nozzles of about 9 N, 40 to 70 g (est.), only if simulation shows many corrections with under 250 ms warning.
- **3D mode:** crash recovery only; shape reversals like $\sin^5$.
- **Drop for now:** turbojets, flapping, omnidirectional cubes, tilting arms, EDFs.
- **Simulator:** model 39 ms motor lag, the reversal dead zone and 1 ms jets so experiment D3 is fair.

#### Your call

1. **Quad or 15° canted hexarotor for version 1?** Quad: simpler, lighter, cheaper. Hexarotor: small instant sideways force and survives a motor loss, but 5% more hover power, two more motors, wider frame.
2. **Jet test bench now or after simulation?** Now gives real thrust and dust data early; waiting avoids spending on a part that may add only centimetres.
3. **0.4 kg or 0.9 kg class?** Smaller turns faster (45° in about 64 against 73 ms, est.) and fits doors, but 200 g payload becomes half its weight.
4. **Park variable pitch?** Best braking precision, but 13 to 15% extra mass and linkages that crashes break.

#### Open questions

- Real inertia, motor lag and 3D-mode dead zone of our build (thrust-stand step test).
- Small CO2 nozzle thrust as the cartridge cools; dust raised; camera blinding.
- Wall and floor effects on canted rotors in corridors.
- How often a wrong map gives under 250 ms of warning (experiment D3).
- I could not open the Omnicopter paper itself (search budget ran out); its facts come from two papers describing it.

#### Sources

- Ali, Gabellieri, Franchi (2026). Exact Thrust-Reversal Limits of Bidirectional Propellers under Bounded Motor Inputs. https://arxiv.org/abs/2608.06991
- Kulkarni, Sundaram (2024). Variable-Pitch-Propeller Mechanism Design, and Development of Heliquad. https://arxiv.org/abs/2404.05591
- Elshaar, Lynch (2026). Design Optimization of Fixed-Configuration Fully Actuated Multirotors. https://arxiv.org/abs/2612.01240
- Rodriguez et al. (2026). AcroRL: Learning Aggressive Quadrotor Inversion using Bidirectional Thrust. https://arxiv.org/abs/2605.24301
- Cuniato et al. (2025). Allocation for Omnidirectional Aerial Robots: Incorporating Power Dynamics. https://arxiv.org/abs/2412.16107
- Hsiao et al. (2025). Aerobatic maneuvers in insect-scale flapping-wing aerial robots. https://arxiv.org/abs/2508.03043
- Momin et al. (2022). Thrust Estimation of Small-scale Turbojet Engines. https://arxiv.org/abs/2205.08330
- Gezer, Skjetne (2025). Maneuvering-based Dynamic Thrust Allocation for Fully-Actuated Vessels. https://arxiv.org/abs/2507.18309
- Cutler, How (2015). Analysis and Control of a Variable-Pitch Quadrotor for Agile Flight. https://dspace.mit.edu/handle/1721.1/109136
- NASA Small Spacecraft State of the Art, In-Space Propulsion (cold gas part). https://www.nasa.gov/smallsat-institute/sst-soa/in-space_propulsion
- Borchers et al. (1994). NASA TM-104021, YAV-8B reaction control bleed. https://ntrs.nasa.gov/citations/19940030488
- Muijres et al. (2014). Flies Evade Looming Targets by Executing Rapid Visually Directed Banked Turns (supplement). https://core.ac.uk/download/216295762.pdf
- Gau et al. (2023). Nature, insect flight muscle modes. https://www.nature.com/articles/s41586-023-06606-3

### 21.4 The body

#### Summary
For a 0.3 to 0.9 kg vehicle, how fast it can turn depends mostly on where its mass sits, not on how strong the frame is. Motors at the arm tips and any heavy part stacked above or below the centre do most of the harm. A compact 3.5-inch layout with the battery and payload kept flat at the centre turns 90° in about 120 ms, against about 170 ms for a 5-inch racing layout. The real stiffness target is to keep frame vibration out of the motor noise band (about 200 to 750 Hz), and that points to short tube or box-section arms rather than flat plates. Drag only matters for the outdoor sprint, while cages cannot save a small vehicle in a head-on hit above about 8 m/s, so the best protection is a light front bumper and joints that break in a controlled way.

#### Findings
*1. Mass layout and turning speed.* Moment of inertia, $J$, measures how hard a body is to spin: $J=\sum_i m_i r_i^2$, where $r_i$ is each part's distance from the spin axis. Angular acceleration is torque divided by inertia, $\alpha=\tau/J$. On an X-layout quad the roll torque is $\tau=\frac{l}{\sqrt2}(T_1+T_2-T_3-T_4)$, where $l$ is the centre-to-motor distance and $T_i$ are the rotor thrusts. When motors dominate $J$, torque grows with $l$ but inertia grows with $l^2$, so $\alpha\propto 1/l$. A published 0.8 kg race quad has $J=1$ g·m² in roll [4].

I modelled four layouts at thrust-to-weight 5, turning rest to rest with motor lag included (motor time constant: time to reach 63% of a new speed; 39 ms measured on Agilicious [1], 25 ms assumed for smaller motors).

| Layout | Mass | $J_{roll}$ (g·m²) | $\alpha$ (rad/s²) | 90° turn |
|---|---|---|---|---|
| D1: 5-inch, 135 mm arms, Agilicious-like parts [1] | 620 g | 1.85 | 393 | 169 ms |
| D2: 3.5-inch, 75 mm arms, battery and payload flat at centre | 454 g | 0.41 | 714 | 121 ms |
| D2b: D2 parts, battery 3 cm above, payload 4 cm below | 454 g | 0.75 | 392 | 155 ms |
| D3: 3-inch ducted, 65 mm arms, +12 g duct per rotor | 492 g | 0.42 | 663 | 125 ms |

Three things stand out. First, on D1, halving $J$ saves 39 ms, while halving the motor lag saves only 21 ms. Second, at small scale, stacking parts vertically (D2b) undoes almost all the gain from short arms, because the motors are now light. Third, an X quad's torque limit is a square: when it tilts toward an arm, only two motors give torque, so the peak torque is $1/\sqrt2$ of the roll value, 29% lower. A hexacopter cuts that gap to 13%.

The inertial measurement unit (IMU, the gyro and accelerometer chip) must sit at the centre of gravity (CG). An offset $r$ adds a false acceleration $\alpha r+\omega^2 r$, which works out to 40 + 25 m/s² at 20 mm, $\alpha$ = 2000 rad/s² and $\omega$ = 35 rad/s.

*2. Stiffness and vibration.* A natural frequency (mode) is the rate at which a part rings when struck. Resonance is when a force pushes at that rate. For an arm with a motor on its tip,
$$f_1=\frac{1}{2\pi}\sqrt{\frac{3EI/L^3}{M_{tip}+0.236\,m_{arm}}}$$
where $E$ is material stiffness, $I$ is the section's bending resistance, and $L$ is the arm length. My estimated motor noise band is 224 to 500 Hz (once per turn) on 5-inch and 335 to 750 Hz on 3.5-inch, with blade-pass tones three times higher. ArduPilot reports that almost all multirotor vibration comes from motor rotation, and that noise above the gyro sampling rate folds down and must be fixed by stiffness or mounting, not filters [17]. Its limits: under 15 m/s² normal, over 60 m/s² almost always breaks position hold, and accelerometers clip at 16 g [15].

| Arm (estimates, beam theory) | Mass | $f_1$ |
|---|---|---|
| 5 mm carbon plate, 12 mm wide, 100 mm long | 9.3 g | 113 Hz |
| 4 mm plate, 10 mm wide, 65 mm | 4.0 g | 183 Hz |
| Printed nylon-carbon, 12×8 mm, 65 mm ($E$≈6 GPa assumed) | 7.5 g | 193 Hz |
| Carbon tube 12/10 mm, 100 mm | 5.4 g | 349 Hz |
| Carbon tube 10/8 mm, 65 mm | 2.8 g | 638 Hz |

Flat plates ring right inside the hover band. A big nylon frame measured 18.8 to 67.8 Hz [18]. Soft springs in the DART collision frame caused vibration in normal flight [5].

*3. Materials.* T700 unidirectional carbon reaches a tensile modulus of 134 GPa and a flexural modulus of 120 GPa at 60% fibre [13]. A tube puts that fibre far from the centre, which is why it wins above. Sandwich panels (two thin skins on a light core) do the same thing for plates: two 0.5 mm carbon skins on a 5 mm foam core are about 11× stiffer than a solid 2 mm plate and 38% lighter (my calculation). Agilicious uses stiff PLA parts with TPU (a rubbery plastic) only where it wants a planned break [1].

*4. Drag at 33 m/s.* Drag is $D=qC_dA$, where $q=\tfrac12\rho v^2$ = 653 Pa at 33 m/s and $C_dA$ (drag area) is shape factor times area. To hold speed, the craft tilts by $\theta=\arctan(D/W)$ and needs a thrust of $T=\sqrt{W^2+D^2}$.

| $C_dA$ (m²), 0.45 kg | Drag | Tilt | Thrust / weight | Power into drag |
|---|---|---|---|---|
| 0.005 | 3.3 N | 37° | 1.2 | 108 W |
| 0.010 | 6.5 N | 56° | 1.8 | 216 W |
| 0.020 | 13.1 N | 71° | 3.1 | 431 W |
| 0.045 | 29.4 N | 82° | 6.7 | 970 W |

Measured references: a 1.5 kg 3DR Solo with rotors spinning has 0.039 m² (NASA wind tunnel data [9]); the 0.85 kg QuaRTM has 0.026 m² level and 0.045 m² at 42° tilt [8]; UZH's range model gives a 0.75 kg 5-inch quad 200 cm² of body area [3]. For rotors, induced drag (drag made by the spinning rotors themselves) is the main drag source [2]. Arm shape matters too: a flat plate facing the flow has $C_d$ = 1.28 and a streamlined airfoil 0.045 [19], so oval or faired arms cut arm drag several times over. Tilting the rotors forward relative to the body, so the body meets the air less flat, raised QuaRTM's top speed by 12.5% and cut power by over 20% at 15 to 20 m/s [8]. Peregreen V4 reached 657.59 km/h with a one-piece printed, drag-shaped body, but published no drag numbers [20]. If the motors keep 60% of their static thrust at speed (an estimate), a 0.45 kg, T/W 5 craft can reach 33 m/s only if $C_dA\le$ 0.019 m². Indoors at 10 m/s, drag is 9% of its 33 m/s value.

*5. Shells and cages.* To stop within a distance $s$ with constant deceleration $a$, you need $s=v^2/2a$. Helmets must keep the peak below 300 g at 6.2 m/s [14]. At 300 g, 33 m/s needs 185 mm of crush and 15 m/s needs 38 mm. Energy is not the hard part, since carbon crush tubes absorb 50 to 100 kJ/kg (aluminium 13, steel 10) [12], so 245 J needs only about 5 g. Stroke is the hard part. Published results:

| Design | Protection mass | Survives |
|---|---|---|
| Flyability Elios 3 cage, 1.9 kg, 48 cm wide | cage, rubber mounts | <2.4 m/s safe, damage at 3 m/s [16] |
| CogniFly exoskeleton (frame and cage fused) | 62 of 236 g | 7 m/s drop [6] |
| Tensegrity shell (rods in tension net) | 95 of 300 g | 11.7 m/s drop, 7.8 m/s wall [7] |
| DART dual-stiffness arms, 1.3 kg | springs, lock | 5500 vs 750 N/m; contact 46 vs 177 ms [5] |

Impacts also saturate sensors and corrupt state estimates [7].

*6. Payload and CG.* Releasing a payload $m_p$ that sat a distance $d$ from the CG moves the CG by $\Delta x=m_pd/(M-m_p)$. For 150 g at 10 mm on a 450 g craft, that is 5 mm, which a 0.14 N thrust difference can fix. The larger effect is the mass drop: hover thrust falls 33% and T/W rises from 5 to 7.5, so the controller must expect a sudden mass change.

#### Cross-field ideas
- *Motorsport chassis stiffness.* In a Winston Cup car, a chassis 5× stiffer in twist than the front suspension lost 10% of roll stiffness, while about 12× lost only 3% [11]. For us, I estimate that the frame should be at least 10× stiffer than the "spring" the attitude controller creates, which puts the first mode at least about 3.5× the control bandwidth. The motor noise band is the harder limit.
- *Beetle elytra.* The diabolical ironclad beetle's wing case takes 149 N. Its laminated jigsaw joints peel apart gradually instead of snapping. A carbon copy of that joint dissipated 158 MPa·mm, against 76.5 for a titanium aerospace fastener of similar strength [10]. A flightless shell is dense (0.97 g/cm³ against 0.51 for a flying beetle) [10], so on a flyer, toughness has to come from the joint shapes, not from thicker walls. Use the idea for arm-to-body joints, plus "latching" shell mounts that slide 40% further before carrying load.
- *Crash structures and structural dynamics.* Helmet physics shows crush distance, not absorber mass, is the limit [12][14]; modal practice says move modes out of the excitation band and kill noise at its source before filtering [17].

#### What this means for our vehicle
- Baseline: 3.5-inch props, 75 mm arms, about 450 g with a 150 g payload, about 24 cm across (wide margin in an 80 cm door).
- Layout: battery, payload and electronics in one flat layer at the rotor plane, with the payload bay on the thrust axis through the CG. Allow no more than 1.5 cm of vertical offset, which costs about 20% extra $J$, against 80% for D2b.
- Frame: carbon tube or box-section arms of 65 mm or less, first mode at 600 Hz or more, on a sandwich-panel centre. IMU hard-mounted at the CG, RPM-tracking notch filters, accelerometer range well above 16 g.
- Aero: a slim pod with all four motors canted forward by the same angle (20 to 45°), so the pod meets the air nearly edge-on at sprint. A shared forward cant wastes no thrust, unlike opposing cants, but the body then hovers nose-up. Target $C_dA\le$ 0.012 m². In braking, the craft shows its broad face, and drag then helps: stopping from 33 m/s at 4 g thrust takes 13.9 m with no drag help and 8.5 m with $C_dA$ = 0.04 (0.45 kg).
- Protection: a TPU front bumper ring of about 10 to 15 g in front of the leading prop tips, plus breakaway arm joints. No full cage.

#### Your call
1. **3.5-inch versus 5-inch.** 3.5-inch turns about 50 ms faster per 90° and fits doors easily. 5-inch has more thrust per disk and more speed margin at 33 m/s.
2. **Tube arms versus flat plates.** Tubes ring about 3.5× higher and weigh less. Plates are cheap and quick to replace.
3. **Bumper versus cage.** A bumper costs about 3% of mass. A cage costs 26 to 32% of mass, adds drag (my estimate is +50% $C_dA$) and inertia, and is still only safe below about 8 m/s.
4. **Forward rotor cant.** A cant cuts sprint drag, but the body hovers tilted and the cameras must be aimed for it.
5. **Quad versus hex.** A hex has a rounder torque envelope (13% weak axis against 29%), but two more motors add mass far from the centre.

#### Open questions
- How much thrust do 3.5-inch props keep at 33 m/s with a 56 to 70° tilt? That one number decides the drag target.
- What is the real first mode of the assembled frame? A tap test on a prototype would tell us.
- Can the water pouch itself serve as a crush element?
- How do the rotors behave when braking drives them into their own wake (vortex-ring risk)?

#### Sources
1. Foehn et al., Agilicious (Science Robotics 2022). https://arxiv.org/abs/2307.06100
2. Bauersfeld et al., NeuroBEM: Hybrid Aerodynamic Quadrotor Model (RSS 2021). https://arxiv.org/abs/2106.08015
3. Bauersfeld and Scaramuzza, Range, Endurance, and Optimal Speed Estimates for Multicopters (RA-L 2022). https://arxiv.org/abs/2109.04741
4. Foehn, Romero, Scaramuzza, Time-Optimal Planning for Quadrotor Waypoint Flight (parts read, Table I). https://arxiv.org/abs/2108.04537
5. Kumar, Patnaik, Zhang, DART dual-stiffness aerial robot (ICRA 2025). https://arxiv.org/abs/2504.18780
6. de Azambuja et al., When Being Soft Makes You Tough (CogniFly). https://arxiv.org/abs/2103.04423
7. Zha et al., Collision-resilient aerial vehicle with icosahedron tensegrity structure. https://arxiv.org/abs/2211.12045
8. Tang, Jain, Mueller, QuaRTM (Frontiers in Robotics and AI 2022). https://pmc.ncbi.nlm.nih.gov/articles/PMC9634085
9. Russell et al., Wind Tunnel and Hover Performance Test Results for Multicopter UAS Vehicles (NASA, 2016). https://rotorcraft.arc.nasa.gov/Publications/files/72-2016-374.pdf
10. Rivera et al., Toughening mechanisms of the elytra of the diabolical ironclad beetle (Nature 2020). https://escholarship.org/content/qt3wr1t21k/qt3wr1t21k.pdf
11. Thompson et al., Effects of Chassis Flexibility on Roll Stiffness of a Winston Cup Race Car (SAE 983051). https://cecas.clemson.edu/~lonny/old/pubs/journal/sae983051.pdf
12. Chen et al., Crashworthiness of Thick CFRP Structures for Railway Vehicles (Polymers 2022, first part read). https://pmc.ncbi.nlm.nih.gov/articles/PMC9696210/
13. Toray T700S data sheet. https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf
14. US CPSC Safety Standard for Bicycle Helmets, 16 CFR 1203. https://www.ecfr.gov/current/title-16/chapter-II/subchapter-B/part-1203
15. ArduPilot, Measuring Vibration. https://ardupilot.org/copter/docs/common-measuring-vibration.html
16. Flyability Elios 3 technical specifications. https://nexxis.com/wp-content/uploads/sites/3/2022/06/20220519_E3_Tech_Spec_web_version.pdf
17. ArduPilot, Managing Gyro Noise with the Dynamic Harmonic Notch Filters. https://ardupilot.org/copter/docs/common-imu-notch-filtering.html
18. Villalobos et al., Structural Analysis Based on Frequency Response of a Quadrotor UAV (Preprints 2024). https://www.preprints.org/manuscript/202405.1686/v1
19. NASA Glenn, Shape Effects on Drag. https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/shape-effects-on-drag/
20. New Atlas, Peregreen V4 speed record. https://newatlas.com/drones/luke-mike-bell-peregreen-v4-guinness-speed

### 21.5 Energy and power

#### Summary
For a 10 to 30 second flight, heat and voltage drop decide the battery size, not stored energy: the packs sized below use only about 20% of their charge. Racing lithium polymer (LiPo) packs give the most usable power per gram, about 9 kW/kg at a 15% voltage drop, roughly three times what cylindrical cells, lithium titanate or supercapacitors deliver over a flight this long. In 45 °C air a pack has only about 15 K (kelvin, the same step size as °C) of room before the usual 60 °C limit. For 20 s at thrust-to-weight 5, a 0.5 kg vehicle needs a six-cell (6S) pack of about 135 g and a 0.9 kg vehicle about 285 g. Maximum thrust drops 15 to 25% late in the flight, so motors must be sized for the sagged voltage, and the truck should keep the pack full and at a set temperature until launch.

#### Findings
*1. Each store has a natural discharge time.* Specific energy $e$ (Wh/kg) over specific power $p$ (W/kg) gives the time a store can run flat out, $t^* = e/p$. We want $t^*$ near 10 to 30 s. Usable power at voltage ratio $\eta = V_{load}/V_{oc}$ follows the hybrid-car formula (cross-field idea 1):

$$p = \frac{\eta(1-\eta)\,V_{oc}^2}{R\,m}$$

$V_{oc}$ is the open-circuit voltage (voltage at rest), $R$ the cell's internal resistance, $m$ its mass. At $\eta = 0.85$ (my calculation from the sources):

| Store | Wh/kg | kW/kg at 15% drop | $t^*$ |
|---|---|---|---|
| Racing LiPo (Bauersfeld model, 222 g 6S pack) | 140 | 9.4 | 53 s |
| Molicel P50B 21700 lithium-ion | 260 | 2.3 to 3.2 | 300 to 400 s |
| A123 26650 lithium iron phosphate (LFP) | 108 | 2.0 | 190 s |
| Toshiba 20Ah-HP lithium titanate (LTO) | 84 | 3.5 (maker's 10 s figure) | 87 s |
| Maxwell BCAP3400 supercapacitor | 7.7 | 8.5 (maker's "usable") | 3 s |
| Aerovox pulse film capacitor | 0.4 | about 52,000 | 27 µs |

Our 20 s mission energy (about 26 kJ) would need about 1.25 kg of supercapacitor cells or 19 kg of film capacitors.

*2. Label C ratings are about twice the real ones.* A C rating gives current as a multiple of capacity (1C empties a pack in an hour). Bauersfeld and Scaramuzza tested 10 LiPo packs from 5C to 70C and fitted a model: a resistance floor of 4.5 mΩ·Ah plus a slower "polarization" drop of about 1.05 mV per W/Ah that builds over 3.3 s. For a Tattu 6S 1400 mAh "150C" pack (222 g), the label current of 210 A drops each cell about 1.2 V and heats it at about 8.5 K/s. At 70C the drop is 14% and heating 1.9 K/s, so the real burst rating is 60 to 70C. A P50B bench test agrees: its 60 A rating lasts only to the 80 °C cut-off; the tester rates it 35 A continuous.

*3. Heat binds first.* A burst leaves no time for cooling, so

$$\Delta T = \frac{\int I^2 R\,dt}{m\,c}, \qquad c \approx 0.8\ \text{J/(g·K)}$$

(the cell heat capacity NASA's Chin et al. use). With current written as C-rate times capacity, $\Delta T = C^2 r\,t/(\mu c)$, where $r$ is resistance times capacity and $\mu$ grams per Ah, so the rise does not depend on pack size. For fixed vehicle power, doubling battery mass halves resistance and doubles heat capacity, so $\Delta T \propto 1/m^2$: extra cells beat any metal heat sink. Heat-limited specific power is

$$p_{th} \approx V_{oc}\sqrt{\frac{c\,\Delta T}{R\,m\,t}} - \frac{c\,\Delta T}{t}$$

For racing LiPo with 15 K allowed: 8.2, 6.1 and 5.0 kW/kg for 10, 20 and 30 s. With 35 K: 11.6, 8.8 and 7.4 kW/kg.

*4. How small the battery can be.* I ran the Bauersfeld model in Python with power from T-Motor F60 Pro V test data (5.1-inch propellers), which fits $P \approx 1297\,(T/2025\,\text{g})^{1.48}$ W per motor. Profile: 1 s at full thrust (thrust-to-weight 5), 1 s at 1.5 g, repeated, plus 15% margin and 15 W of electronics.

| Vehicle | Peak power | 20 s pack (6S) | Mass | Lowest V/cell | Heat rise | Charge used |
|---|---|---|---|---|---|---|
| 0.5 kg | 1.05 kW | 0.85 Ah | 135 g | 3.58 | 10 K | 18% |
| 0.9 kg | 2.5 kW | 1.8 Ah | 285 g | 3.51 | 13 K | 21% |

At 30 s the 0.9 kg pack heats 21 K, more than the room left in 45 °C air. Packs under 1 Ah per cell lie outside the fitted range and the model lacks lithium depletion (finding 5), so small sizes are optimistic. Rule of thumb: pack mass ≈ peak electrical power ÷ 9 kW/kg (1 kW needs about 110 g, 4 kW about 440 g).

*5. Sag cuts thrust late in the flight.* At full throttle, motor speed follows voltage and thrust follows speed squared, so $T_{max} \propto V^2$. In the simulations the last full-thrust burst gets 76 to 87% of the first burst's thrust, and 67 to 77% of what a design at 4.2 V per cell predicts. Joby, an electric air-taxi maker, found a worse effect at high current: the electrolyte runs out of lithium ions near one electrode ("lithium depletion") and voltage falls off a cliff, even at 67% charge. A pulse at 25 °C showed it; the same pulse at 45 °C did not. LiHV packs (charged higher, commonly 4.35 V per cell) add about 0.15 V, and since we use only 20% of the charge the gain lasts all flight: last-burst thrust rises from 0.70 to 0.77 of the 4.2 V design value (estimate).

*6. 6S or 8S.* At equal mass, 6S 1.8 Ah and 8S 1.35 Ah behave the same per cell. Only current changes: 119 A against 89 A at 2.5 kW, and 30 W against 17 W lost in 2.1 mΩ of leads and connector. But the APD 80F3 electronic speed controller (ESC, the motor driver) is rated to 34 V, while a full 8S LiHV pack is 34.8 V before braking spikes.

*7. Motors and ESCs.* The F60 Pro V gives 1297 W for 10 s from 33.8 g (38 kW/kg); the 0.9 kg vehicle needs about 545 W per motor. Bauersfeld measured 80 to 85% motor efficiency near peak, so I estimate 68 W average loss per 34 g motor, about 80 K in 20 s without cooling. Plain N-grade magnets are rated to 70 to 80 °C, SH to 150 °C, so from 45 °C we need SH (a heat-resistant grade) or better. The APD 80F3 rates 80 A over 60 s in 33 m/s airflow (140 A burst, 20 g); our motors draw 25 to 30 A.

*8. Wires, connectors, capacitors.* The Amass XT60 (30 A, 60 A instantaneous, 0.55 mΩ) is too small. Wire heats at $\dot T = J^2\rho/(d\,c_p)$ ($J$ current per area, $\rho$ resistivity, $d$ density, $c_p$ heat capacity): at 120 A, 12 AWG (American Wire Gauge) gains 6.6 K/s and 10 AWG 2.6 K/s. ESC input ripple is $\Delta V \approx I D(1-D)/(f C)$: 30 A, 48 kHz (assumed) and 470 µF give 0.33 V.

#### Cross-field ideas
1. *Hybrid cars (INL FreedomCAR test manual).* Cars rate batteries by power at the end of a 10 s pulse at a minimum voltage, $P = V_{min}(V_{oc}-V_{min})/R$; the goal was 25 kW from at most 40 kg, a power-to-energy ratio near 83 per hour (ours: about 300 on the energy used). Copy the idea: pulse each pack for 1 s before launch to measure resistance, so the planner knows real thrust.
2. *F1 hybrid system (Honda), the successor of KERS (kinetic energy recovery system).* The store may give 4 MJ per lap at 120 kW, 33 s of full power, our mission length, from about 31 kg. Honda lowered resistance with carbon nanotubes and thinner separators, and cools each cell from the side because terminals overheat. For us: pull heat out through the tabs into a copper bus bar.
3. *Drag racing (Lawless "Rocket" bike, Machine Design).* 1,980 lithium nanophosphate cells, 14.2 kWh, 250 lb, about 800 hp, 7 s runs: about 5.3 kW/kg. The article says each run "needs all" the energy, yet 800 hp for 7 s is about 1.2 kWh, 8% of the pack. Drag racers also haul unused energy to get power.
4. *Railgun capacitors (Grater et al.; General Atomics; Wetz).* Film capacitors hold 1.4 J/g; General Atomics' record capacitor holds 415 kJ, only 16 times our mission energy. The idea worth taking is the split: a slow main source ("prime power") charges a fast store, and the truck is our prime power. In Wetz's tests an LFP module's 30C run ended when solder on its terminal melted: joints fail before cells.
5. *Electric aircraft (NASA X-57; Chin et al.).* A passively cooled X-57 module went from 17 to 60 °C in one flight-profile discharge (the design asks up to 132 kW for 45 s per side); cell self-heating starts near 135 °C. Temperature, not charge, ends the flight.
6. *Electric air taxis (Joby).* Joby reports "seconds of hover left". We should give the planner "seconds of full thrust left".

#### What this means for our vehicle
- Use a 6S racing LiPo or LiHV pack sized at peak power ÷ 9 kW/kg: about 135 g for 0.5 kg, 285 g for 0.9 kg (20 s). For 30 s add about 25%.
- Skip supercapacitors, LTO, 21700 cells and cold gas as main power. A supercapacitor across the battery uses only 23% of its energy over a 24 to 21 V swing. Cold gas gives 490 to 690 N·s of push per kg against about 8,000 to 12,000 for LiPo driving propellers, though a 1 m/s sideways kick on 0.5 kg costs only 0.85 g of gas.
- Size motors for full thrust at 3.5 V per cell under load, with SH magnets and 50 to 80 A ESCs.
- Keep the vehicle on a breakaway truck power cable: run electronics from it, top off just before launch (aging does not matter), hold the pack shaded at a set temperature, run the 1 s pulse, then let go. A catapult saves little: kinetic energy at 33 m/s is only 270 to 490 J.
- Use 10 AWG leads under 10 cm, twisted; solder or bolt the pack; fit 470 to 1,000 µF of low-resistance capacitors at the ESC.

#### Your call
1. *Voltage drop:* 15% (heavier pack, steady thrust) or 25% (pack about 30% lighter, late thrust near 56% of design).
2. *Temperature ceiling:* 60 °C, or 80 °C for a one-flight pack (the P50B datasheet's cut-off): 35 K of room instead of 15 K and a lighter pack, but less runaway margin beside a trapped person.
3. *Launch temperature:* near 25 °C (more room, higher resistance, depletion risk) or 35 to 40 °C (lower resistance, less room). I lean warm until tests decide.
4. *6S or 8S:* 6S is simpler with ESC margin; 8S cuts current 25% and wire loss about 45%.
5. *LiHV:* about 7% more thrust all flight, but it breaks 34 V ESC limits on 8S.
6. *Mission time:* at 0.9 kg, 30 s needs about 25% more battery than 20 s.

#### Open questions
- Resistance at 25, 35 and 45 °C for our real packs, to set launch temperature.
- Whether small racing cells hit lithium depletion at 60 to 70C within 20 s.
- Thrust and power at 33 m/s; this study used static data.
- Real motor and magnet temperatures over an indoor flight.
- Mass of thermal-runaway protection near a person.
- A datasheet check of LiHV voltage (my search budget ran out first).

#### Sources
- Bauersfeld, Scaramuzza, "Range, Endurance, and Optimal Speed Estimates for Multicopters," RA-L 2022. https://arxiv.org/abs/2109.04741
- Goshtasbi et al. (Joby), "Enhanced Equivalent Circuit Model for High Current Discharge of Lithium-Ion Batteries with Application to eVTOL Aircraft," 2024. https://arxiv.org/abs/2408.07926
- Molicel INR-21700-P50B datasheet. https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf
- Molicel P50B bench test. https://e-cigarette-forum.com/threads/bench-test-results-molicel-p50b-60a-5000mah-21700.986092
- Tattu R-Line V5 1400 mAh 6S 150C. https://www.gensace.de/tattu-r-line-version-5-0-1400mah-22-2v-150c-6s1p-lipo-battery-pack-with-xt60-plug.html
- Maxwell K2 BCAP3400 datasheet. https://www.mouser.com/datasheet/2/257/Maxwell_Technologies_k2_2_85v_ds_3000619en_1-1179621.pdf
- Toshiba 20Ah-HP SCiB press release. https://news.toshiba.com/press-releases/press-release-details/2022/Toshiba-Launches-20Ah-HP-SCiBTM-Rechargeable-Lithium-ion-Battery-Cell-That-Delivers-Both-High-Energy-and-High-Power/default.aspx
- A123 ANR26650M1A datasheet. https://www.robocore.net/upload/lojavirtual/ANR26650M1A_Datasheet_APRIL_2009.pdf
- INL, FreedomCAR Battery Test Manual, 2003. https://avt.inl.gov/sites/default/files/pdf/battery/freedomcar_manual_04_15_03.pdf
- Honda, F1 Powertrain ESS. https://global.honda/en/tech/motorsports/Formula-1/Powertrain_ESS/
- Machine Design, "Electric motorcycle tops 200 mph," 2012. https://www.machinedesign.com/batteriespower-supplies/electric-motorcycle-tops-200-mph
- Grater et al., "Characterization of High Energy Density Capacitors Under Projected U.S. Navy ETC Gun Operating Conditions." https://apps.dtic.mil/sti/pdfs/ADA639616.pdf
- General Atomics, capacitor energy record, 2016. https://www.ga.com/general-atomics-breaks-capacitor-record-for-energy-content
- Wetz, "Energy Storage Devices as Prime Power Supplies for Low Energy, High Voltage Marx Generators," AFRL 2017. https://apps.dtic.mil/sti/pdfs/AD1048822.pdf
- Hernandez-Lugo et al., "X-57 Maxwell Battery: From cell level to system level design and testing," NASA. https://ntrs.nasa.gov/api/citations/20180005737/downloads/20180005737.pdf
- Chin et al., "Battery Cell-to-Pack Scaling Trends for Electric Aircraft," NASA. https://openmdao.org/pubs/chin_battery_scaling_2021.pdf
- T-Motor F60 Pro V data. https://store.tmotor.com/goods.php?id=1217
- APD 80F3 ESC. https://papaya-aqua-bdtx.squarespace.com/80f3
- Eclipse Magnetics, neodymium grades. https://www.eclipsemagnetics.com/site/assets/files/2399/neodymium_grades_data.pdf
- Amass XT60 datasheet. https://mrsdprojects.ri.cmu.edu/2025teamb/wp-content/uploads/sites/84/2025/05/xt60.pdf

### 21.6 Sensing without GPS

Key words. An **IMU** (inertial measurement unit) measures turning and acceleration. **Odometry** is tracking your own motion step by step; **drift** is the error it builds up. **Latency** is the delay from an event to the motors reacting. **VIO**, **LIO** and **RIO** are odometry from camera, lidar or radar, each combined with the IMU. **Doppler** is the shift in a radar echo caused by motion, so it gives speed directly.

| Sensor (example) | Mass, power | Rate, latency | Accuracy at speed | Dark | Smoke, dust | Featureless corridor |
|---|---|---|---|---|---|---|
| IMU | grams, milliwatts | 200 to 400 Hz in cited systems, about 1 ms | drifts 1 to 9 cm in 1 s (calc.) | works | works | works |
| VIO camera | light (estimate) | 30 to 60 Hz, about 40 ms (Swift, brief) | at up to 10 m/s: 16.7 m RMS raw, 0.54 m with landmarks [4] | fails | fails, VIO diverged in fog [6] | 20% drift [6] |
| LIO, Livox Mid-360 + FAST-LIO2 | 265 g, 6.5 W [14] | 200,000 points/s; state at 200 Hz, under 1 ms [2] | flown at 20 m/s, 0.13 m tracking error [2] | works [2] | 905 nm lidar fails near 1 m visibility [10] | blank corridors give few constraints [7] |
| Event camera, GenX320 | 3 mW sensor [18] | pixel delay under 150 µs at 1000 lux [18] | dodges from about 3 m [3] | needs light | weak in low contrast [3] | needs texture |
| Depth camera, RealSense D435i | 72 g, 1.6 W [2] | about 30 fps (estimate) | useful only 3 to 5 m [2] | own light helps | Kinect depth failed below 8 m visibility [10] | ok up close |
| mmWave radar, TI AWR class | tens of grams (estimate) | 15 to 100 Hz; 13.7 ms processing on a Raspberry Pi 4 [3] | RIO drift 0.81% of distance [6]; 0.23 m range cells [3] | works | works; 80% detection in smoke [3] | Doppler still gives speed [5] |
| Optical flow, PAA3905 | 3.5 mA [15] | 126 Hz [15] | max speed = 7.2 × height [15] | needs over 5 lux or IR lamp | fails (estimate) | needs texture |
| UWB, DWM3000 | 23×13×3 mm [16] | not stated | under 30 cm in 3D [16] | works | works | needs anchors |
| Thermal LWIR, Lepton 3.5 | 0.9 g, 150 mW [17] | 8.7 Hz (export version) [17] | too slow for steering | works | works [10] | needs heat contrast |
| Truck radar, outside-in | 0 g, or a small tag | unknown; 20 to 50 ms (estimate) | wall delay adds 10 to 60 cm per wall (estimate) | works | works | works |

#### Summary

No sensor chain can keep the vehicle "blind for only a few centimetres": 3 cm is 3 ms at 10 m/s and 0.9 ms at 33 m/s, but the fastest outside-looking pipelines take about 17 ms (my estimate). That is the wrong frame, because the IMU predicts motion during the delay, so latency costs under 2 mm in normal flight. The real limits are slow motors (39 ms), seeing surprises early enough (about 2 m ahead at 10 m/s), and drift between absolute position fixes. Radar is the only onboard sensor that survives dark, smoke and blank walls together, so the core should be IMU plus radar, corrected by the preloaded map and by truck fixes, with lidar as an optional clear-air upgrade.

#### Findings

**1. The blind-distance target.** Distance moved during a delay $t$ is

$$d = v\,t .$$

For $d = 3$ cm, $t$ must be 6 ms at 5 m/s, 3 ms at 10 m/s and 0.9 ms at 33 m/s. But the vehicle is never truly blind. Between updates the IMU keeps predicting, and the only error left comes from acceleration the model did not expect, $\delta a$:

$$e = \tfrac{1}{2}\,\delta a\,t^2 .$$

With $\delta a = 2$ m/s² and $t = 40$ ms, $e = 1.6$ mm. Only the inner loop (IMU to motors) needs millisecond speed, and it runs in about 2 ms.

**2. Surprises set the sensing range.** Mandaokar and Rinner (2026) give the distance at which an obstacle must be seen [3]:

$$d_{crit} = R_{sum} + v\left(t_{lat} + \sqrt{2R_{sum}/a}\right)$$

where $R_{sum}$ is the needed side step and $a$ the side acceleration. A thrust-to-weight ratio of 5 gives $a = g\sqrt{5^2-1} \approx 48$ m/s². With $R_{sum} = 0.3$ m and $t_{lat} = 60$ ms, a dodge needs 2.0 m of warning at 10 m/s, 3.7 m at 20 m/s and 6.0 m at 33 m/s; a full stop needs 1.6, 5.4 and 13.3 m. Detection range mattered far more than latency: a 10 ms faster sensor gained only 0.15 m [3].

**3. Drift is the real enemy.** IMU-only error grows as $\tfrac{1}{2} b t^2$. A 2 mg (0.02 m/s²) accelerometer bias reaches 2 cm in 1.4 s; a 1° tilt error leaks gravity and reaches 2 cm in 0.5 s. With an aided speed error $\sigma_v$, error reaches 2 cm after $0.02/\sigma_v$ seconds: 0.4 s for 0.05 m/s. Measured drift: LIO about 0.07% of distance (7 m/s handheld) [7], RIO 0.81% [6], VIO 13 to 20% under hard motion [6]. Over a 100 m trip that is 7 cm, 81 cm and 13 to 20 m. So the vehicle needs an absolute fix 5 to 10 times per second.

**4. Measured failures.** In fire smoke, 905 nm lidar and cameras were affected at about 4 m visibility and failed near 1 m, while a 26 GHz radar changed under 6% and long-wave infrared (LWIR, heat) cameras kept working [10]. VIO in dark, blank rooms grew to 77 cm error after 30 to 40 s, while MiFly's radar, ranging to a tag on the wall, stayed near 14 cm [1]. Shape-matching methods drifted or diverged over flat ground; Doppler speed, which ignores shapes, kept working [5]. I found no measured glass numbers.

**5. Odd details others skip.**
- The radar setup in [3] reads speed correctly only up to $v_{max} = \lambda/(4T_cN_{tx}) = 16.2$ m/s. At 30 m/s, walls ahead would show the wrong speed. At 77 GHz, 40 m/s needs $T_cN_{tx} \le 24$ µs.
- The Mid-360 sees only from 7° below the horizon to 52° above [14], so mounted normally it barely sees the floor ahead.
- Propellers blew away the test fog in [6]. In rubble our own airflow will raise dust in front of cameras and lidar.
- Doppler needs full attitude correction: yaw alone left a 1.5 m/s error at 45° tilt [3].

**6. Total sense-to-act time** (sense + compute + link, plus the 39 ms motor delay, my estimates from the cited stage times): IMU loop about 41 ms, lidar 56 ms, event camera 58 ms, radar 68 ms, 30 Hz camera VIO 87 ms. Plan for the worst case: one car localizer averaged 40.8 ms but hit 294 ms at the 99.99th percentile [9].

**7. Fusion.** Use an error-state Kalman filter (ESKF: IMU predicts, other sensors correct the error) with the IMU as the backbone, as in [5] and [7]. Feed it radar Doppler speed, radar scan-to-map matches, and truck fixes. Keep about 1 s of past states, apply each late measurement at its true time, and re-predict [4]. Small timing errors corrupt fast-changing roll and pitch [4], so all sensors need hardware timestamps.

**8. Matching against the radar map.** A 2025 drone radar system held error at 0.35 to 0.55 m by matching against a prior map, after stacking several sparse radar frames into one denser "keyframe" [5]. Racing drones cut VIO error from 16.7 m to 0.54 m using known landmarks [4]. A car system with a 15 cm map grid storing mean and variance per cell reached 9 to 12 cm [8].

**9. Door budget.** A 30 cm vehicle in an 80 cm door has 25 cm per side. With tracking, localization and map errors of 5, 8 and 10 cm, the combined error is $\sqrt{0.05^2+0.08^2+0.10^2} = 13.7$ cm, so the 2-sigma value (27 cm) already exceeds the margin.

#### Cross-field ideas

- **Bats.** In the "terminal buzz" before catching prey, bats call over 160 times per second, limited by their throat muscles, not by echo overlap [11]. Idea: raise the radar frame rate near doors and turns. In [3], dropping from 100 to 33 Hz cut timely warnings from 283 to 183 of 300 throws.
- **Fly eyes.** CurvACE, a 1.75 g artificial compound eye with 630 lenses, sees 180° × 60° at 300 Hz and showed image expansion 0.3 s before a collision [12]. Time to contact is $\tau = \theta/\dot{\theta}$ (image size over its growth rate), with no distance needed. Idea: a wide, low-resolution flow ring as a cheap backup in lit, clear rooms.
- **Firefighting.** Radar and LWIR cameras beat every other sensor in smoke [10]. A Lepton 3.5 weighs 0.9 g but runs at 8.7 Hz [17], so at 10 m/s it moves 1.15 m per frame. Use it to confirm the person, not to steer.
- **Command guidance.** When a ground radar tracks and steers a vehicle, error depends on range, and one best time constant balances noise against lag [13]. Idea: tune how much the filter smooths truck fixes, and weight each fix by its range.
- **Self-driving cars.** Storing a variance per map cell lets the matcher ignore cells that changed or were never reliable, and a minimum variance limits the damage from an outdated map [8].
- **MiFly turned around.** MiFly's tag shifts its echo to a known frequency so it stands out from clutter [1]. Put the tag on the vehicle so trucks can pick it out of the building's echoes.

#### What this means for our vehicle

- Core: IMU plus a single-chip mmWave radar in an ESKF, with chirps designed for at least 40 m/s.
- Indoor speed cap near 10 m/s, so surprises need only 2 m of warning.
- Absolute fixes at 5 to 10 Hz: trucks tracking a tag on the vehicle, plus radar-to-map matching. Correct truck ranges for wall delay $w(\sqrt{\varepsilon_r}-1)$, with $w$ the wall thickness: about 20 to 40 cm for 20 cm of concrete if the wall's electrical constant $\varepsilon_r$ is 4 to 9 (assumed values).
- Map: occupancy plus uncertainty per voxel, sent with the path.
- Optional Mid-360 lidar, tilted down, only on a vehicle near 0.9 kg (it is 265 g); a Lepton for finding the person.

#### Your call

1. **Lidar or radar as main sensor.** Lidar is proven at 20 m/s with centimetre accuracy but weighs 265 g and fails in dense smoke. Radar is light and smoke-proof but blurry (about 23 cm range cells, sparse points), and in what I read it was flown near obstacles only up to about 7 m/s.
2. **Trust the trucks.** Truck fixes stop drift at no onboard mass, but add a radio link that can fail, plus wall delay errors.
3. **Indoor speed cap.** 10 m/s covers 100 m in 10 s with 2 m warning distance; 20 m/s doubles reach but needs about 4 to 5 m.
4. **Thermal camera.** It costs 0.9 g and helps find the person, but adds a part that cannot steer.

#### Open questions

- How well can trucks track a small tagged vehicle through several walls, and how fast can they send fixes?
- How do glass and metal-coated windows look at 1 to 3 GHz (map) and 60 to 77 GHz (onboard)?
- Does RIO hold up at 10 to 30 m/s with propeller or gas-jet clutter?
- Can a low-frequency truck map be matched reliably against high-frequency onboard radar?
- How much dust does our airflow raise in rubble?

#### Sources

1. Lam et al., 3D Self-Localization of Drones using a Single Millimeter-Wave Anchor (MiFly), 2023. https://arxiv.org/abs/2310.08778
2. Ren et al., Safety-assured high-speed navigation for MAVs (SUPER), Science Robotics 2025. https://github.com/hku-mars/SUPER (paper PDF in repository)
3. Mandaokar and Rinner, RADAR Perception for Dynamic Obstacle Avoidance onboard small-scale Quadrotor UAVs, 2026. https://arxiv.org/abs/2608.01855
4. Novák et al., Onboard UAV State Estimation for Fast Flights Without External Localization Systems (A2RL), 2026. https://arxiv.org/abs/2602.01860
5. Zhu et al., Robust 4D Radar-aided Inertial Navigation for Aerial Vehicles, 2025. https://arxiv.org/abs/2502.15452
6. Michalczyk, Radar-Inertial Odometry for Computationally Constrained Aerial Navigation, PhD thesis, 2025 (chapters 1 to 4 read). https://arxiv.org/abs/2602.04631
7. Xu et al., FAST-LIO2: Fast Direct LiDAR-inertial Odometry (key sections read). https://arxiv.org/abs/2107.06829
8. Levinson and Thrun, Robust Vehicle Localization in Urban Environments Using Probabilistic Maps, ICRA 2010. https://fileadmin.cs.lth.se/ai/Proceedings/ICRA2010/MainConference/data/papers/1912.pdf
9. Lin et al., The Architectural Implications of Autonomous Driving: Constraints and Acceleration, ASPLOS 2018. https://people.computing.clemson.edu/~jmarty/projects/lowLatencyNetworking/papers/EmergingApplicationSystems/AutonomousVehicles/AutonomousCarConstraints.pdf
10. Starr, Rangefinding in Fire Smoke Environments, PhD dissertation, Virginia Tech, 2016 (first part read). https://vtechworks.lib.vt.edu/items/d7fdffcf-494d-40bb-a54a-6315de467ef3
11. Elemans et al., Superfast Muscles Set Maximum Call Rate in Echolocating Bats, Science 2011 (abstract). https://ui.adsabs.harvard.edu/abs/2011Sci...333.1885E
12. Floreano et al., Miniature curved artificial compound eyes, PNAS 2013. https://pmc.ncbi.nlm.nih.gov/articles/PMC3677439
13. Alpert, Miss distance analysis for command guided missiles, J. Guidance 1988 (abstract). https://www.ll.mit.edu/r-d/publications/miss-distance-analysis-command-guided-missiles
14. Livox Mid-360 specifications. https://www.livoxtech.com/mid-360/specs
15. PAA3905 optical flow sensor notes. https://github.com/kriswiner/PAA3905
16. Qorvo DWM3000 product page. https://www.qorvo.com/products/p/DWM3000
17. Teledyne FLIR Lepton series datasheet. https://www.mouser.com/catalog/specsheets/Teledyne_Lepton_Series_7-28-23.pdf
18. Prophesee GenX320 sensor page. https://www.prophesee.ai/event-based-sensor/

### 21.7 Thinking and control

#### Summary

The best measured trackers of fast 3D paths share one part: INDI (incremental nonlinear dynamic inversion), an inner loop that measures the real push on the vehicle and corrects it every millisecond instead of trusting a model. With INDI underneath, a cheap "flatness" controller and a costly predictive controller (MPC) track equally well, about 10 to 12 cm error at up to 20 m/s. MPC wins only on paths needing more thrust than exists. For us the hard limit is not the controller but the 30 cm map error, which closes an 80 cm door to a fast vehicle unless onboard sensors correct it. So: plan on the trucks, replan onboard while always keeping a safe stopping path, and fly on INDI.

#### Findings

**1. Controllers, measured head to head.** RMSE is root-mean-square position error. TWR is thrust-to-weight ratio.

| Method | Best result | Compute | Weak spot |
|---|---|---|---|
| Flatness control (DFBC: turns the path's derivatives straight into attitude and thrust) + INDI | 0.122 m mean RMSE, up to 19.4 m/s [1] | 0.020 ms | Short-sighted on impossible paths |
| Nonlinear MPC (re-solves a 1 s optimal plan 100 times a second) + INDI | 0.102 m; 48% lower error than DFBC on impossible paths [1] | 2.7 ms, Jetson TX2 | 68% crashes with 50 ms state delay, DFBC 6.7% [1] |
| INDI on both loops + flatness | 6.6 cm at 12.9 m/s, 2.1 g [2] | 16 µs at 2 kHz, 400 MHz microcontroller | Needs motor speed sensors |
| Reinforcement learning (RL): small network trained in simulation | 108 km/h, 12.58 g; 85 to 100% success where optimal control got 0 to 50% [3] | Tiny, 100 Hz | Trained per track; hard to inspect |
| PID inner loop (hobby default) | NMPC+PID 0.343 m, 3.4 times worse [1] | Trivial | Lags under disturbances |

Removing INDI raised error 364% (NMPC) and 705% (DFBC); removing the drag model, only 122 to 144% [1]. The INDI rule asks only for the change from what is measured:

$$\mu_c = \mu_f + J\,(\dot\Omega_c - \dot\Omega_f), \qquad (\tau b_z)_c = (\tau b_z)_f + a_c - a_f$$

$\mu$ is torque, $J$ inertia, $\dot\Omega$ angular acceleration, $a$ linear acceleration, $f$ a filtered measurement, $c$ a command [2]. Any unmodelled push (suction, gust, dropped payload) shows in $a_f$ and is cancelled next step.

RL won not by optimizing better (given the same goal, MPC had lower error) but by optimizing a better goal: "progress to the next gate" instead of "stay on a timed path". The timed optimal path only survived on the real drone at a lower thrust limit, 6.12 s instead of 4.92 s [3].

**2. Why quadrotors curve, and what full actuation changes.** A quadrotor pushes only along its body axis. Differentiating its force equation gives [2]:

$$j = \tau R\,[i_z]_\times\,\Omega + \dot\tau\, b_z$$

Sideways jerk $j$ (change of acceleration) needs body rotation $\Omega$, and rotation needs torque. My estimate for our vehicle (0.70 kg with payload, 20 cm frame, TWR 6): about 520 rad/s², so swinging the thrust 90° takes about 110 ms plus 30 ms motor lag. A fully actuated vehicle (rotors pointing different ways) skips the rotation; its limit becomes motor speed change [4]. On a 30°-tilt hexarotor (TWR 2.8), INDI held 0.0074 m mean position error during attitude steps, versus 0.252 m for model-based control [4]. The tilt costs $1-\cos 30° = 13\%$ of lift.

Edge case: a quadrotor accelerates up at $(TWR-1)g$, about 5 g for us, but down at only 1 g unless it flips (about 155 ms, estimate). "Down-and-left, hard" is its worst move; reversible propellers fix this.

**3. Planning and replanning.** Pipeline: A* shortest-path search on the voxel grid (3D cubes), shortcut to straight lines, grow convex free-space boxes (a "corridor"), optimize a smooth path inside.

- SUPER plans a fast path through known and unknown space plus a backup path that stops inside known-free space, at 10 Hz in 10 to 47 ms on an Intel NUC (map update 1 to 5 ms). In 1,080 simulated flights it had zero collisions; baselines collided in 12.8% to 38.3%. Real flights: 20 m/s, 0.13 m tracking error [5].
- LOONG puts the corridor inside a contouring MPC (MPCC: maximise progress along the path, penalise sideways error). A small network sets timing in 0.3 ms and search takes 0.5 ms, so it replans at 100 Hz. It flew 18 m/s among obstacles and averaged 22.1 m/s versus SUPER's 16.2 m/s in simulation [6].

The map error sets the speed. In a 90° bend the widest arc has radius $r=(2+\sqrt2)\,w_{\text{eff}}$, where $w_{\text{eff}}$ is corridor width minus vehicle width (0.30 m) minus twice the margin, and $v=\sqrt{a\,r}$. With 46 m/s² usable push (80% of our estimated maximum):

| Corridor | Margin 0.30 m (raw map) | Margin 0.05 m (sensor-corrected) |
|---|---|---|
| 0.8 m door | cannot pass | 8.0 m/s |
| 1.2 m | 6.9 m/s | 11.3 m/s |
| 2.0 m | 13.2 m/s | 15.9 m/s |

Before a blind corner, $v\,t_{\text{lat}} + v^2/2a = d_{\text{vis}} - \text{margin}$. With 20 ms delay, 1.5 m of visible free space allows 9.7 m/s and 5 m allows 20 m/s. 40 ms of delay at 10 m/s is 40 cm, more than the map error.

**4. Surface effects and payload release.**
- Ground: extra lift $F_G(h)=g_2/h^2+g_1$; the tilt-levelling torque peaks near 0.18 m; compensation cut error 45.3% [7].
- Narrow spaces: 1.4 N (ground) and 1.3 N (ceiling) extra force on a 1.05 kg drone, versus 0.5 N mid-height. INDI cut error 41 to 43%, including a 6.9 m/s fan gust. A 0.39 m drone managed only about 1 m/s in 0.6 m tunnels [8].
- Wall: up to 1.08 N suction (10% of weight) within 13 cm on a ducted 1 kg drone; suction-aware MPC reached 2.0 to 2.1 cm error [9].
- Payload release (estimate): dropping 0.15 kg gives a 2.7 m/s² upward jump; corrected within 50 ms, drift is about 3 mm. Without translational INDI, a 30% mass error left 0.32 to 0.48 m error [1].

**5. Loop rates and compute.** Motor speed loop 500 Hz [1]. INDI 300 to 2,000 Hz [1][2]. MPC 100 to 250 Hz, 2.7 to 10 ms per solve [1][6][8]. Replanning 10 to 100 Hz [5][6]. A Jetson Orin NX ran perception, planning and MPC at 250 Hz [8]. Control needs no GPU; perception and RL training do.

#### Cross-field ideas

- **F1 lap-time optimisation [10].** Race planners use distance along the track as the clock, not time. A planner with an overestimated grip envelope promised a lap 2.65 s faster than optimal but drove 1.51 s slower; an accurate learned envelope lost only 0.72 s. As in [3]: plan with the push you can really deliver.
- **Missile guidance [11].** Proportional navigation steers by cancelling the rotation of the line of sight to the target, classically $a = N V_c \dot\lambda$ (gain $N$, closing speed $V_c$, line-of-sight turn rate $\dot\lambda$). Impact-time variants also arrive at a set time within acceleration limits. For us: when the onboard sensor finds the real door 30 cm from the map's door, a microsecond-cost law can re-aim the last metres and keep the schedule.
- **Cerebellum [12].** The brain is thought to run paired forward models (predict a command's result) and inverse models (choose the command), weighted by a context prior and by prediction error; a forward model also hides feedback delay (Smith predictor). For us: a mode bank (payload on or off; near ground, ceiling, wall). The map gives the prior before we arrive; INDI's measured error confirms it. In [7], predicted feedforward plus INDI beat INDI alone.
- **Fly evasion [13].** Fruit flies start an escape 43 ± 8 ms after a fast looming stimulus, close to the brief's 40 ms for Swift. They roll fast, then actively counter-roll, within a few 5.3 ms wingbeats: the quadrotor move of rolling the thrust and stopping on time.
- **Chess-style anytime search [14].** ARA* returns a usable plan at once with a proven bound (cost at most ε times optimal), then tightens it. On 20 million states its first plan took 556 ms versus 11.2 s for optimal search. Our 30 × 30 × 10 m building at 10 cm is 9 million voxels.
- **Contact-rich planning [15].** Allowing bounces found faster paths in 1 m tunnels; the caged test drone survived 6.5 m/s hits, keeping 43% of its normal speed. With a cage, a misplaced wall becomes a bump.

#### What this means for our vehicle

1. **Inner loop:** INDI on acceleration and rotation, STM32H7-class microcontroller, 1 to 2 kHz, motor RPM feedback [2]; it absorbs payload release, suction and gusts.
2. **Middle loop:** DFBC first; add corridor-constrained MPCC at 100 Hz on an Orin NX-class computer when paths reach the thrust limit [1][6]. Keep sensor-to-motor delay under 20 ms.
3. **Planning:** trucks compute the path before launch, ARA*-style, improving during the outdoor leg (100 m at 33 m/s is 3 s). Onboard, replan at 50 to 100 Hz with a fast path through map-believed space and a backup stop inside sensor-confirmed space [5].
4. **Map as prior:** re-measure doors and corners onboard to about 5 cm before committing.
5. **Speeds:** 7 to 11 m/s in 1.2 m corridors, 8 m/s through corrected doors, 33 m/s only outdoors (stopping takes 11.7 m and 0.71 s).

#### Your call

- **Controller:** DFBC+INDI is cheap and tolerates delay but is short-sighted at the limit. MPC-type control handles the limit but costs 100 times the compute and crashed more with delay [1]. RL was fastest and most robust in racing but needs a good simulator and is hard to verify. Suggested: DFBC, then MPCC; RL as research.
- **Airframe:** a quadrotor has the most thrust per gram and is proven above 20 m/s, but needs about 110 ms to swing its thrust 90°. Full actuation gives instant sideways push for about 13% lift loss and more mass. A hybrid (quadrotor plus side thrusters or reversible props) sits between.
- **Map trust:** treating unknown space as free collided in 31.2% of simulated flights (Bubble planner [5]); backup paths cost some speed and gave zero collisions.

#### Open questions

- How strong is our own prop wash in an 80 cm doorway at 8 m/s? Tunnel data stops near 1 m/s [8].
- Is the 30 cm map error random, or whole walls shifted?
- How much delay does truck-based tracking add, and can a forward model hide it?

#### Sources

1. Sun et al., "A Comparative Study of Nonlinear MPC and Differential-Flatness-Based Control for Quadrotor Agile Flight," 2022. https://arxiv.org/abs/2109.01365
2. Tal and Karaman, "Accurate Tracking of Aggressive Quadrotor Trajectories using Incremental Nonlinear Dynamic Inversion and Differential Flatness," 2021. https://arxiv.org/abs/1809.04048
3. Song et al., "Reaching the Limit in Autonomous Racing: Optimal Control versus Reinforcement Learning," 2023. https://arxiv.org/abs/2310.10943
4. Yilmaz et al., "Control of Fully Actuated Aerial Vehicles: A Comparison of Model-based and Sensor-based Dynamic Inversion," 2026. https://arxiv.org/abs/2605.12071
5. Ren et al., "Safety-assured high-speed navigation for MAVs" (SUPER), 2025; PDF in https://github.com/hku-mars/SUPER
6. Guan et al., "LOONG: Online Time-Optimal Autonomous Flight for MAVs in Cluttered Environments," 2026. https://arxiv.org/abs/2601.07434
7. Yang et al., "Ground-Effect-Aware Modeling and Control for Multicopters," 2025. https://arxiv.org/abs/2506.19424
8. Qiang et al., "Disturbance-Aware Flight for Aerial Robots in Narrow Space," 2026. https://arxiv.org/abs/2607.17476
9. Yang et al., "Wall Inspector: Quadrotor Control in Wall-proximity Through Model Compensation," 2025. https://arxiv.org/abs/2509.21496
10. Piccinini et al., "Kineto-Dynamical Planning and Accurate Execution of Minimum-Time Maneuvers on Three-Dimensional Circuits," 2025. https://arxiv.org/abs/2502.03454
11. Gopikannan et al., "Bounded-Input True Proportional Navigation for Impact-Time Control," 2026. https://arxiv.org/abs/2605.13669
12. Wolpert, Miall and Kawato, "Internal models in the cerebellum," 1998. https://wolpertlab.neuroscience.columbia.edu/sites/default/files/content/papers/WolMiaKaw98.pdf
13. Muijres et al., "Flies Evade Looming Targets by Executing Rapid Visually Directed Banked Turns," 2014 (abstract and supplement). https://authors.library.caltech.edu/records/fgsdt-n4t54
14. Likhachev, Gordon and Thrun, "ARA*: Anytime A* with Provable Bounds on Sub-Optimality," 2003. https://papers.nips.cc/paper/2003/file/ee8fe9093fbbb687bef15a38facc44d2-Paper.pdf
15. Zha and Mueller, "Exploiting collisions for sampling-based multicopter motion planning," 2020. https://arxiv.org/abs/2011.04091

### 21.8 The link through walls

Key words. **dB** (decibel) is a power ratio on a log scale: every 10 dB is ten times less power. **EIRP** is transmit power counted as if sent by an ideal antenna in every direction (ERP is the same idea, 2.15 dB lower). **Sensitivity** is the weakest signal a receiver can still decode. **Fade margin** is spare power kept for unlucky spots. **LoRa** is a slow, very robust radio modulation; **ExpressLRS** (ELRS) is open-source drone control firmware built on it.

#### Summary

The main link should be a narrow-band 868 MHz LoRa-type radio, with 2.4 GHz as a second band carrying the same packets. A 20 cm concrete wall costs about 7.5 dB at 868 MHz, 15 dB at 2.4 GHz and 28 dB at 5.8 GHz, so at UAE drone power limits 868 MHz crosses 5 to 7 walls, 2.4 GHz about 2, and 5.8 GHz video almost none. Delay is not the real limit: a 20 ms old fix is 60 cm wrong at 30 m/s, but a fix stamped with its measurement time can be replayed against the motion-sensor history, leaving under 1 cm if clocks agree within 0.3 ms. Fiber gives a perfect link for about 10 g per 150 m, but above about 17 m/s a fiber wrapped round a sharp corner is stressed past the level common fiber is tested to, and a reversing vehicle flies into its own line. On link loss the vehicle keeps flying its stored path under a time-limited permission, slowing in steps, while all four trucks repeat any abort.

#### Findings

**1. Wall loss by band.** ITU-R P.2040 gives each material a permittivity $\varepsilon' = a f^b$ (how much it slows the wave) and a conductivity $\sigma = c f^d$ (how much it soaks up), with $f$ in GHz [3]. Concrete: $a=5.24$, $c=0.0462$, $d=0.7822$. Brick: $a=3.91$, $c=0.0238$, $d=0.16$. Loss inside the material is about

$$A \approx 1636\,\frac{\sigma}{\sqrt{\varepsilon'}}\ \text{dB per metre}.$$

My run of the full slab formula, which adds reflections at both faces:

| Band | 20 cm concrete | 20 cm brick |
|---|---|---|
| 868 MHz | 7.5 dB | 5.0 dB |
| 2.44 GHz | 14.8 dB | 5.8 dB |
| 5.8 GHz | 27.5 dB | 6.3 dB |
| 6.5 GHz (UWB) | 29.9 dB | 6.1 dB |
| 8.0 GHz (UWB) | 35.0 dB | 6.3 dB |

The material fits start at 1 GHz, so the 868 MHz row is extrapolated. Odd details: brick hardly changes with frequency, and concrete bends a slanted wave toward the wall's normal (60° outside becomes 22° inside), so slanted paths add only about 8% thickness.

**2. Real buildings are worse and vary a lot.** NIST carried transmitters through 12 large buildings and listened outside. Mean levels were roughly 20 to 70 dB below an outdoor reference, with a spread (standard deviation) of 12 to 14 dB at nearly every frequency [1]. Stairwells were best and spots behind elevator cores worst, so the planner should prefer stairwell routes when costs tie; lower bands generally got in better, but none won everywhere [1][2]. To cover 95% of spots with a 12 dB spread, keep $F = 1.645\,\sigma \approx 20$ dB. Energy-saving coated windows cost 15 to over 30 dB, more than a concrete wall at 868 MHz; plain single glass costs under 10 dB [5].

**3. Link budget.** Free-space loss ($d$ in m, $f$ in Hz) and walls that still fit:

$$L_{fs} = 20\log_{10} d + 20\log_{10} f - 147.55, \qquad N_w = \frac{P_{EIRP} + G_r - L_{fs} - S - F}{L_w}.$$

Sensitivities $S$ come from the ELRS source code [8]: 868 MHz at 200 packets/s, −112 dBm; at 50/s, −120 dBm; 2.4 GHz at 500/s, −105 dBm; at 150/s, −112 dBm. For 5.8 GHz video I estimated −88 dBm (10 MHz channel). Vehicle antenna 0 dBi, 80 m from truck, 20 cm concrete walls, 20 dB fade margin:

| Downlink | Power | Walls crossed |
|---|---|---|
| 868 MHz, 200/s | 50 mW ERP | 5.6 |
| 868 MHz, 50/s | 50 mW ERP | 6.7 |
| 2.4 GHz, 500/s | 100 mW EIRP | 1.8 |
| 2.4 GHz, 150/s | 100 mW EIRP | 2.3 |
| 5.8 GHz video | 100 mW EIRP | 0.1 |

At 30 m add about one wall at 868 MHz. Rules cap what is sent, not receive gain, so a 10 dBi truck panel adds about 1.3 walls to the uplink. NIST's worst deep interiors (around −70 dB at 900 MHz [1]) exceed even the 868 MHz budget and need relays or fiber.

**4. Data rate and delay.** LoRa's raw rate is $R = SF \cdot BW/2^{SF} \cdot CR$: 26.8 kbps at spreading factor 6 down to 5 kbps at 9 (500 kHz bandwidth). Our need is small because the path is on board: a 14-byte fix (time, x, y, z in 1 cm steps, error size) at 50 Hz is 5.6 kbps, against 3GPP's 60 to 100 kbps for piloted drones [14]. Estimated delay (half a packet slot plus air time, from the code's timing [8]): 7 ms at 868 MHz 200/s, 29 ms at 50/s, 2.5 ms at 2.4 GHz 500/s.

**5. The hardest question: delay versus clocks.** A fix treated as "now" is off by $e = v\tau$: 60 cm for 20 ms at 30 m/s. If the fix carries its measurement time, the vehicle inserts it at that moment in its stored IMU (motion sensor) history and replays forward, as PX4 flight software does with its "delayed fusion horizon" [18]. Then

$$e \approx \delta v\,\tau + \tfrac{1}{2} b\,\tau^2 + v\,\delta t .$$

With velocity error $\delta v = 0.3$ m/s and accelerometer bias $b = 0.05$ m/s², a 20 ms fix is off by 6 mm and a 100 ms fix by 3 cm. The last term rules: clock offset $\delta t$ must stay under 0.33 ms for 1 cm at 30 m/s, and the stamp must be the radar's measurement moment, not the send time.

**6. Speed shortens fades.** Multipath fades (spots where reflections cancel) repeat every half wavelength, 17 cm at 868 MHz and 6 cm at 2.4 GHz, so at 30 m/s each lasts about one packet (6 ms or 2 ms). Two diversity antennas need that spacing: easy at 2.4 GHz, hard on a small body at 868 MHz. Quarter-wave antennas are 8.6 cm and 3.1 cm.

**7. Beacon beats echo.** A radar echo crosses each wall twice: four 20 cm walls at 2.4 GHz cost 118 dB, against 59 dB for a signal the vehicle sends itself. Uplink packets can double as a tracking beacon. But walls slow radio ($n = \sqrt{5.24} = 2.29$): each 20 cm wall adds about 0.26 m of apparent distance (NIST measured 0.8 m for a 0.5 m slab [4]), which the map must correct.

**8. Fiber.** Payout fiber is 125 µm glass in a 250 µm coating; the FOG-M missile used about 10 km [15]. Mass is about 0.067 g/m, so 150 m weighs 10 g plus spool (suppliers quote 70 to 93 g/km for 30 km spools [17]); delay is 0.75 µs. Payout tension is $T = \rho_\ell v^2$. The trailing airborne length wraps corner edges, with bend radius about $R \approx \sqrt{EI/T}$ and bending stress $\sigma_b = E a / R$ (glass $E$ = 72 GPa, $a$ = 62.5 µm). My estimates:

| Speed | Tension | Corner radius | Bend stress |
|---|---|---|---|
| 10 m/s | 7 mN | 11 mm | 0.40 GPa |
| 20 m/s | 27 mN | 5.7 mm | 0.79 GPa |
| 33 m/s | 74 mN | 3.4 mm | 1.32 GPa |

Common fiber is proof-tested at 100 kpsi (0.69 GPa); ORNL lists payout fiber proof-tested to 400 kpsi (2.76 GPa), with loss starting near 2.5 mm radius and breaks near 1.25 mm [15]. Bend-tolerant G.657.B3 fiber is rated to 5 mm [16]. The US Army notes drones striking their own line, risk growing with every object circled, and drag from long lines [13].

**9. UAE rules.** The only band table I found is TDRA's 2022 draft [6]; the approved Version 3.0 (1 June 2026) was reported without bands [7]. Draft, without a licence: 863 to 870 MHz at 25 mW ERP with duty-cycle or listen-before-talk limits, 915 to 921 MHz at 25 mW ERP, 2.4 GHz at only 10 mW EIRP, 5.8 GHz at 25 mW EIRP. With a UAS authorization: airborne control at 863 to 870 MHz 50 mW ERP, 2.4 and 5.8 GHz 100 mW EIRP; other powers case by case; licensed mobile networks allowed. A 200/s link is on air 88% of the time (4.38 of every 5 ms [8]), far beyond duty-cycle limits, so it needs the authorization. ELRS's EU868 hop plan (863.3 to 869.6 MHz) fits that band [9].

#### Cross-field ideas

- **Underwater acoustic navigation.** Eustice et al. put the send time and sender position inside every broadcast; each vehicle computes range itself from one-way sound travel time (125 µs timing, pings 5 to 20 s apart) and fuses it with dead reckoning [11]. Our fix packets should use this format, and one broadcast serves several vehicles.
- **Mine radio.** Tunnels act as waveguides: waves pass only if the wavelength is under twice the opening [10]. So a 10 cm gap in rubble passes 2.4 GHz (needs over 6 cm) but not 868 MHz (over 17 cm), a reason to keep 2.4 GHz.
- **DARPA Subterranean Challenge.** A NASA JPL-led team's robots dropped radios when the weakest link's signal-to-noise ratio fell below a threshold, used other robots as relays, and returned toward good signal when data piled up; effective range was 68 to 173 m [12]. Our twist: a relay dropped at 10 m/s slides about 10 m (friction 0.5), so the fast vehicle cannot drop its own.
- **Fiber-guided missiles.** The FOG-M report's payout fiber and bend limits (finding 8) set our fiber choice; it also lists debris at payout as a failure [15].

#### What this means for our vehicle

1. **Main radio:** a dual-band LoRa-type chip (the LR1121, which ELRS already drives in dual-band modes [8]) with custom firmware: 100 to 200 packets/s of timestamped fixes, small map patches and a signed abort flag. About 2 to 5 g plus an 8.6 cm antenna (estimate).
2. **Four-truck time slots:** each truck repeats every packet in its own slot, so the link only needs the fewest walls to any side; trucks receive on 10 dBi panels.
3. **Clocks:** radio frames set the shared clock; target under 0.1 ms.
4. **Video:** not over radio deep inside. Use fiber, or low-rate snapshots on 2.4 GHz within two walls of a truck.
5. **Relays:** beyond about 5 walls from every side, park a second vehicle at an opening, or aim truck antennas at broken windows (near 0 dB), not coated glass (about 30 dB).
6. **Link-loss ladder:** gap under 100 ms, carry on; 100 to 500 ms, slow to a speed the onboard sensors can stop within; permission expired (about 1 s), go to the next planner-marked safe spot and hover. Abort repeats in every frame from all trucks for 0.5 s. The last 2 to 3 m to the person is always slow and onboard-sensed.
7. **Radar coexistence:** a band filter on the vehicle, plus agreed time slots or skipped radar frequency steps.

#### Your call

1. **868 MHz main plus 2.4 GHz second (recommended), or 2.4 GHz only.** 868 MHz crosses about twice the walls, but tops out near 27 kbps and needs a longer antenna.
2. **Radio first with fiber as an optional module (recommended), or fiber first.** Fiber gives unlimited data, no permit and no radar clash for 10 g, but limits corners to about 15 m/s with common fiber, forbids reversing, can snag on rubble and works once.
3. **Continue on link loss (recommended), or stop.** Continuing protects the 10 seconds that matter but flies on an older map; stopping protects the vehicle but may strand it in a collapsing building.
4. **Apply to TDRA now** for UAS authorization and higher truck power. Weeks of paperwork, in exchange for 10 to 14 dB (1 to 2 walls at 868 MHz) and legal flights.
5. **Relay vehicle, or window aiming only.** A relay vehicle reaches deep rooms but doubles the hardware.

#### Open questions

- Which band and power the trucks' radar uses (mapping team).
- The final TDRA Version 3.0 band table.
- Real UAE wall types, rebar, and concrete soaked by firefighting water.
- LoRa at 30 m/s with 2 to 6 ms fades: measure with two cheap ELRS modules through campus walls.
- Fiber round real rubble edges at 5 to 20 m/s: bench test.
- Deep-space delay-tolerant networking was not checked (search limit reached).

#### Sources

1. Holloway et al., "Attenuation of Radio Wave Signals Coupled Into Twelve Large Building Structures," NIST TN 1545, 2008. https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1545.pdf
2. Remley et al., "Measurements to Support Broadband Modulated-Signal Radio Transmissions for the Public-Safety Sector," NIST TN 1546, 2008 (first part read). https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1546.pdf
3. ITU-R P.2040-3, "Effects of building materials and structures on radiowave propagation above about 100 MHz," 2023. https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2040-3-202308-I!!PDF-E.pdf
4. Stone, "Electromagnetic Signal Attenuation in Construction Materials," NISTIR 6055, 1997 (text sections read). https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf
5. Rodriguez et al., "Radio Propagation into Modern Buildings: Attenuation Measurements in the Range from 800 MHz to 18 GHz," IEEE VTC Fall 2014. https://vbn.aau.dk/ws/files/204386691/modern_attenuation_IEEE.pdf
6. TDRA, Public Consultation on Regulations for UAS radio, 25 Oct 2022 (draft). https://assets.samenacouncil.org/initiatives/open_consultations/TDRA_-_20221025-Public-Consultation-TDRA-Regs-on-UAS.pdf
7. TechAfrica News, "UAE expands regulatory oversight of drone communications with new TDRA framework," 2026. https://techafricanews.com/2026/07/21/uae-expands-regulatory-oversight-of-drone-communications-with-new-tdra-framework/
8. ExpressLRS source, rate and sensitivity tables (common.cpp). https://raw.githubusercontent.com/ExpressLRS/ExpressLRS/master/src/src/common.cpp
9. ExpressLRS source, hop plans (FHSS.cpp). https://raw.githubusercontent.com/ExpressLRS/ExpressLRS/master/src/lib/FHSS/FHSS.cpp
10. NIOSH, "Advanced Tutorial on Wireless Communication and Electronic Tracking: Communication System Performance." https://archive.cdc.gov/www_cdc_gov/niosh/mining/content/emergencymanagementandresponse/commtracking/advcommtrackingtutorial2.html
11. Eustice, Whitcomb, Singh, Grund, "Recent Advances in Synchronous-Clock One-Way-Travel-Time Acoustic Navigation," 2006. https://robots.engin.umich.edu/publications/reustice-2006a.pdf
12. Saboia et al., "ACHORD: Communication-Aware Multi-Robot Coordination with Intermittent Connectivity," arXiv 2206.02245, 2022. https://arxiv.org/pdf/2206.02245
13. US Army CALL, "Fiber Optic Drones: Posing a Significant C-UAS Challenge," 2025. https://www.army.mil/article/287737/fiber_optic_drones_posing_a_significant_c_uas_challenge
14. Muruganathan et al., "An Overview of 3GPP Release-15 Study on Enhanced LTE Support for Connected Drones," arXiv 1805.00826. https://arxiv.org/abs/1805.00826
15. Adams et al., "Material Evaluation of Optical Fibers and Payout Bobbins: An Overview," ORNL/ATD-26, 1990. https://apps.dtic.mil/sti/pdfs/ADA220104.pdf
16. ITU-T, G.657 fiber categories overview. https://itu.int/dms_pub/itu-t/oth/0b/04/T0B040000542C01PDFE.pdf
17. Unmanned Aerial Online, "Fiber-optic FPV drones: how the spool works," 2026. https://unmanned-aerial.com/fiber-optic-fpv-drones-how-the-spool-works/
18. PX4, "Tuning the ECL EKF" (delayed fusion horizon; first part read). https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf.html

### 21.9 The payload

#### Summary

The best first payload is a link, not supplies: a two-way voice pod with a locator tag, a whistle and a dust mask, about 70 to 90 g. A 150 mL water pouch equals only 6 to 9 minutes of the drip that crush guidance asks for, so water belongs on a second flight. Dropping 100 to 200 g is easy for the controller if planned. The real dangers are an off-centre push, downwash blowing dust at the person, and anything faster than a few m/s near their chest or head.

#### Findings

**1. What a trapped person needs.**
- *Crush syndrome*: squeezed muscle dies and, once the weight lifts, floods the blood with potassium that can stop the kidneys or heart. INSARAG's medical note says it "may develop after only one hour of compression" and asks for 1 to 1.5 L/h of saline into a vein (IV) before lifting (ERA and Sever and Vanholder say 1 L/h); drinking is a slow fallback. So $150\text{ mL} \div 1000\text{ mL/h} = 9$ minutes: water buys comfort, not treatment.
- INSARAG and ERA both say to avoid NSAIDs (ibuprofen-type painkillers), which harm the kidneys. **Sending painkillers could hurt a crush patient.**
- Ready.gov tells trapped people to cover their mouth and to bang on a pipe or use a whistle instead of shouting.
- The wait is days, not minutes. Macintyre et al. found rescues after 48 hours in 18 of 34 earthquakes, and survival up to 13 to 14 days.
- Chile mine rescue (2010): 5% glucose solution, gels and rehydration tablets first, solid food days later, oxygen-enriched air through its own borehole after the miners said the air was poor, then lights on timers.
- Oxygen is a poor buy. My estimate (resting use 0.25 L/min O₂, 0.2 L/min CO₂): in a sealed 1 m³ void, CO₂ reaches 3% after about 2.5 h, before O₂ falls to 15% (about 4 h). Extra oxygen does nothing about CO₂.

**2. Value per gram.** Masses are cited or marked as estimates; the benefit score (1 to 5, first 24 hours) is my judgment.

| Item | Mass | Benefit | Per 10 g | Reason |
|---|---|---|---|---|
| Passive radar tag | 4 g (RECCO) | 3 | 7.5 | Marks the spot, no battery |
| Dust mask | ~5 g (est.) | 2 | 4 | Victims are covered in dust |
| Whistle, 115 dB | ~8 g (est.) | 3 | 3.8 | Signals without shouting |
| LED and coin cell | ~8 g (est.) | 2 | 2.5 | See injuries, calm |
| Active beacon | 11.8 g (AirTag) | 3 | 2.5 | Close-range finding |
| Two-way voice pod | 40 to 60 g (est.) | 5 | ~1 | Triage, instructions |
| Glucose gel | ~30 g (est.) | 1 | 0.3 | Small help after hours |
| Water, 150 mL | ~155 g | 2 (4 after a day) | 0.13 | Thirst |
| Foil blanket | ~50 g (est.) | 1 (3 if cold) | 0.2 | Low value in UAE heat |
| Oxygen can | 100 g or more | 0 to 1 | under 0.1 | Wrong gas; fire risk |
| Painkillers | a few g | negative | n/a | Harm crush patients |

Per gram the small items win. In absolute value the voice pod wins: medics learn how many people are there and how long a limb has been pinned, which sets the order of digging.

**3. What exists.** Everdrone (Schierbeck et al., 2023) winched an 800 g defibrillator down from 30 m, with a siren on touchdown: 58 of 72 deliveries succeeded, no adverse events, median 3 min 14 s before the ambulance. The BRINC Ball police throw phone weighs 0.8 kg (20 to 24 h talk, survives 10 ft drops onto concrete), five times our budget. US Air Mobility Command's HOPE packages wrap 6 oz (about 170 g) of water in slow-falling foam; in Haiti, people wanted water more than food in the first hours.

**4. Holding it.** The plan's baseline (sections 8.4 and 8.6) is 750 g dry with about 35 N of thrust. With TWR the thrust-to-weight ratio:

$$\text{TWR} = \frac{T_{max}}{(m_{dry}+m_p)\,g},\qquad m_{p,max} = \frac{35}{4 \times 9.81} - 0.75 = 0.142\text{ kg}$$

The T1 pass mark (TWR at least 4) caps the payload at **142 g**. At 200 g, TWR is 3.76 and braking from 33 m/s grows from 13.6 m to 15.3 m. Drag is $F = \tfrac12\rho C_D A v^2$. At 33 m/s, a blunt 6 cm pouch hung outside adds about 1.5 N (11 to 22% of total vehicle drag), a streamlined pod 0.4 N, and an internal bay nothing. The centre of gravity (CG, the balance point) must stay on the thrust axis, so the bay sits at the centre.

**5. Releasing it.** If thrust is unchanged when mass $m_p$ leaves:

$$a_{up} = g\,\frac{m_p}{m_{dry}}$$

That is 2.0 m/s² for 150 g off 750 g, and 3.3 m/s² for 100 g off 300 g. My 1D simulation (2 Hz height loop, 39 ms motor lag) gives a 0.3 cm rise when the new mass is fed forward at release, and 0.9 cm with a 100 ms late estimate.
- Hanover et al. flew a 750 g, TWR 4.5 quadrotor (like our baseline) with an adaptive controller and an unknown 450 g payload: height error under 1 cm, against over 35 cm for the plain controller.
- AeroThrow released 200 g from a 1.59 kg vehicle with an electromagnet; adding force and moment estimates cut landing error from 15.4 cm to 5.9 cm. When asked to tolerate timing errors, its planner slowed until the throw became a drop, then nearly a placement.
- In Chen et al.'s simulation, an Euler-angle controller diverged after a 0.5 kg impact; a quaternion-based one recovered.

The hidden risk is spin. An eject impulse $J = m_p \Delta v$ applied at distance $r$ from the CG gives $\omega = J r / I$. With an estimated $I \approx 2.5\times10^{-3}$ kg m², ejecting 150 g at 1 m/s from 3 cm off-centre spins the vehicle at about 100°/s. A gravity drop along the thrust axis gives almost none.

**6. Safety for the person.** Kinetic energy $E = \tfrac12 m v^2$:

| Object | 33 m/s | 13.4 m/s | 5 m/s | 2 m/s |
|---|---|---|---|---|
| Vehicle 0.9 kg | 490 J | 81 J | 11 J | 1.8 J |
| Vehicle 0.3 kg | 163 J | 27 J | 3.8 J | 0.6 J |
| Payload 0.15 kg | 82 J | 13.5 J | 1.9 J | 0.3 J |

- *Commotio cordis* is sudden death from a blow over the heart at the wrong moment of the heartbeat. Link et al. hit young pigs with a baseball-sized object at 30 mph (13.4 m/s, about 13 J). Nine of ten impacts timed to the vulnerable window caused fibrillation. Softer safety balls cut it from 8 of 23 to 2 of 26. **Our payload weighs about as much as a baseball.**
- EU and UK class C1 drones must transfer under 80 J to a head, or weigh under 900 g: a survival limit, not an injury limit.
- Softness counts at equal energy: average force $F \approx E/s$ over stopping distance $s$. A 150 g pouch dropped 0.3 m carries 0.44 J: about 22 N through 2 cm of foam, about 220 N through 2 mm of hard plastic.
- *Downwash* is the air the propellers push down: $v_i = \sqrt{T/(2\rho A)}$. For 0.75 kg on four 5.1-inch props this is 7.6 m/s, about 15 m/s further down. Hovering over a dusty person blasts grit into their eyes.

**7. The payload as a sensor.** Harmonic radar sends one frequency and listens for exactly double. Only a tag with a diode answers, so rubble stays silent at the doubled frequency. Riley's group has tracked bees this way since 1996; insect tags in that UK program weighed about 2 mg and were detected to about 700 m. RECCO reflectors weigh 4 g, need no battery, and are found at up to 80 m through air and 20 m through packed snow. Our trucks already transmit, so a harmonic receiver could make a 4 g tag a lasting mark at the person.

#### Cross-field ideas

- **Mine rescue and bird feeding: open the request line first.** In Chile, later deliveries followed what the miners reported, such as oxygen. Hen harrier females call to the male, and their calls track how hungry the chicks are (Redpath et al., 2017). Flight 1 carries the link; flight 2 brings what the person asks for.
- **Humanitarian airdrop: make the gift the soft part.** HOPE packages are foam around water, and TRIADS boxes split into small units in mid-air. Pack water as soft 50 mL cells, not one bottle.
- **Sports injury: same mass, softer shell.** Safety balls cut fibrillation about four times (Link et al.).
- **Spacecraft: arrive slow, leave on a plan.** OSIRIS-REx touched Bennu at 10 cm/s and began backing away 6 s after contact. Our final metre should be slow, with the exit pre-planned.

#### What this means for our vehicle

1. **Internal payload bay at the CG**, about 120 × 50 × 40 mm (0 N added drag versus 1.5 N hung).
2. **Payload budget: 100 g target, 142 g hard cap** on the 750 g baseline.
3. **Flight 1 contact pod, 70 to 90 g (estimate):** voice pod (sub-GHz radio, speaker, microphone, LED, about 300 mAh battery), 4 g harmonic tag, whistle and dust mask in a soft foam shell, with recorded instructions in Arabic, English, Urdu, Hindi and Tagalog.
4. **Release by gravity through the CG, with no spring**: an electromagnet or servo latch. Feed the new mass forward at release, and use quaternion attitude control.
5. **Handover: brake below 2 m/s, then drop from 0.3 m or less, 1 to 1.5 m beside the person, never over them.** Braking from 5 m/s at 3 g takes 0.17 s; the fall takes 0.25 s; impact is 0.44 J into 2 cm of foam.
6. **Limits:** no release above 3 m/s near a person, nothing faster than 2 m/s within 1 m of a head, and a failed release means hold and abort.

#### Your call

- **Comms first or water first?** Comms gives triage and calm and sets up flight 2; water is a tangible gift but scores about 0.13 per 10 g. Recommended: comms first.
- **Drop a pod, or land the vehicle and stay as the radio?** Staying gives about 16 Wh of leftover battery (about 32 h at 0.5 W, estimate) and a camera, with no mass jump. But a damaged LiPo can catch fire beside the person, propellers are a hazard, and each mission costs a vehicle. Recommended: drop a pod.
- **Allow more than 142 g?** That needs more thrust, or accepting TWR under 4 (200 g brakes 1.7 m longer than 100 g).
- **Add a harmonic receiver to the trucks?** It costs a second receive chain, and gives a battery-free marker that lasts for days.

#### Open questions

- How much does rebar-filled rubble weaken the doubled-frequency return? Test it in gprMax.
- Can 1 to 3 kbps voice cross 2 to 3 walls on a sub-GHz link? Bench test.
- How accurate is a drop without motion capture?
- Should the pod roll, stick or bounce on broken surfaces?

#### Sources

- INSARAG MWG, Medical Management of the Entrapped Patient with Crush Syndrome (2023): https://www.insarag.org/wp-content/uploads/2023/03/Attachment-C-MWG-The-Medical-Management-of-the-Entrapped-Patient-with-Crush-Syndrome-final-draft-March-2023.pdf
- Sever and Vanholder, Management of Crush Syndrome Casualties after Disasters: https://pmc.ncbi.nlm.nih.gov/articles/PMC3678930
- ERA, Crush Recommendations Field Version: https://www.era-online.org/wp-content/uploads/2025/09/CRUSH-RECOMMENDATIONS-FIELD-VERSION.pdf
- Ready.gov, Earthquakes: https://www.ready.gov/earthquakes
- Macintyre et al., time-to-rescue analysis (abstract): https://cambridge.org/core/journals/prehospital-and-disaster-medicine/article/surviving-collapsed-structure-entrapment-after-earthquakes-a-timetorescue-analysis/D24F04BFBA9EDA264EA11010418B09B5
- Schierbeck et al., drone-delivered AEDs (2023): https://www.vgregion.se/contentassets/74ed4a24d73c4f648bcc87aa22721539/schierbeck-et-al-the-lancet-dh-aed-drones-231123.pdf
- Hanover et al., Adaptive Nonlinear MPC for Quadrotors: https://arxiv.org/abs/2109.04210
- Li et al., AeroThrow: https://arxiv.org/abs/2507.13903
- Chen et al., Dual-Channel Adaptive NMPC: https://arxiv.org/abs/2507.15261
- Link et al., commotio cordis model (abstract): https://pubmed.ncbi.nlm.nih.gov/9632447/
- Regulation 2019/945, class C1: https://regulatorylibrary.caa.co.uk/2019-945/Content/Regs/PART 2 - Requirements for a class C1 Unmanned aircraft system.htm
- AMC, safer airdrop of supplies: https://www.amc.af.mil/News/Article-Display/Article/144588/airmen-finding-safer-ways-to-airdrop-supplies-purify-water-for-disaster-victims/
- AFPN, TRIADS ration drops: https://www.globalsecurity.org/military/library/news/2003/01/mil-030129-afpn01.htm
- NASA, OSIRIS-REx sample collection transcript: https://svs.gsfc.nasa.gov/vis/a010000/a014100/a014179/TAG_Science_Transcript.html
- Redpath et al., hen harrier begging calls: https://pmc.ncbi.nlm.nih.gov/articles/PMC5477127
- DFID report R5457, harmonic radar: https://assets.publishing.service.gov.uk/media/57a08dc0ed915d3cfd001bbe/R5457a.pdf
- Riley et al., Tracking bees with harmonic radar (record): https://repository.rothamsted.ac.uk/item/87582/tracking-bees-with-harmonic-radar
- RECCO (Wikipedia, citing Grasegger 2016, Granhed 2015): https://en.wikipedia.org/wiki/RECCO
- BRINC Ball specs: https://measur.ca/products/brinc-ball
- Apple AirTag specs: https://support.apple.com/126203
- 2010 Copiapó mine health issues: https://en.wikipedia.org/wiki/Health_issues_during_the_2010_Copiap%C3%B3_mining_accident
- REI, Fox 40 whistle: https://www.rei.com/product/881344/fox-40-classic-safety-whistle

### 21.10 Surviving crashes and faults

#### Summary
No cage of our size survives a head-on hit at 33 m/s. Stopping from that speed within 50 g needs about 2 m of crush, so survival indoors depends on keeping the speed *into* the wall low (about 3 to 5 m/s), not on stronger armour. The best published flying robots survive 4 to 8 m/s hits with protection weighing 10 to 36% of the vehicle, and only touch sensing lets them keep flying after hits above about 3 m/s. A normal four-rotor drone that loses a rotor can only survive by spinning at 14 to 30 rad/s, and fault detection takes 30 to 130 ms, about as long as the vehicle has before it tips over in hard flight. So we need a layout that keeps full control after any single rotor loss, without waiting for detection.

#### Findings
*1. What protection buys.* A tensegrity frame is made of stiff rods held apart by tight strings, so a hit is shared out as pulling and pushing instead of bending.

| Design (source) | Vehicle mass | Protection share | Speed |
|---|---|---|---|
| Tensegrity shell [1] | 300 g | 95 g (32%) | wall hit 7.8 m/s survived; 11.7 m/s drop survived; 14.4 m/s broke a string |
| Normal propeller-guard frame [1] | 250 g | n/a | broke in an 8.0 m/s drop |
| Swarm micro-drone [2] | 25 g | 3 g (12%) | 4 m/s |
| Arthropod-style soft exoskeleton [2] | under 250 g | whole frame | 7 m/s |
| Compliant-arm quadrotor [2],[3] | about 1.4 kg | arms | 5.9 m/s |
| RMF-Owl cage, mine robot [2] | about 1.5 kg | 145 g (about 10%) | not given |
| GimBall, free-rotating cage [2],[3] | 385 g | 140 g (36%) | keeps flying up to about 1.5 m/s |

In simulation at 5 m/s, the tensegrity's highest stress averaged 34.4 MPa against 100.5 MPa for a propeller guard of equal mass [1].

*2. Stroke sets the damage, not energy.* Impact energy is $E=\tfrac12 mv^2$. For $m=0.6$ kg that is 7.5 J at 5 m/s and 327 J at 33 m/s. The peak deceleration depends on the crush distance $d$ (the "stroke"):

$$a_{\text{ideal}}=\frac{v^2}{2d}\qquad a_{\text{spring}}\approx\frac{v^2}{d}\qquad a_{\text{peak}}=\frac{a_{\text{mean}}}{\text{CFE}}$$

The first is a perfect constant force; the second a linear spring, as in NASA's packaging manual [14]. CFE (crush force efficiency) is mean force over peak force; real crush tubes reach only 12 to 39% [13]. My calculation for a spring with 3 cm of stroke gives 31 g at 3 m/s, 85 g at 5 m/s, 340 g at 10 m/s and 3,700 g at 33 m/s. Absorbing the energy is cheap: crush tubes hold 8.6 to 17.5 J per gram [13], so 7.5 J needs under 1 g of material. The limit is stroke length.

*3. Contact on purpose.* In a glancing hit, only the speed component into the wall matters: $v_n=v\sin\theta$. At 10 m/s and a 10° angle, $v_n=1.7$ m/s. With an assumed friction of 0.3 and restitution (bounce) of 0.3, sliding speed drops by at most $\mu(1+e)v_n\approx0.7$ m/s. Bredenbeck et al. put 3.5 g Hall-effect contact switches on a tensegrity and react within 2 ms [3]. In simulation, touch sensing recovered from hits up to 8 m/s, an accelerometer trigger up to 3 m/s, and no trigger only 0.5 m/s. Real hardware recovered at 2.3 to 3.7 m/s [3]. Other robots map rooms by bumping into walls or use collisions as velocity measurements [2].

*4. Losing a rotor.* A quadrotor that loses one or two opposite rotors gives up yaw (heading) control and spins: about 14 to 20 rad/s with one lost and 27 to 30 rad/s with two lost (0.5 kg vehicle) [7]. Sun et al. used INDI, a controller that measures the actual turning response and corrects the difference instead of trusting a model. It flew a two-rotor Bebop at up to 8.8 m/s, against 6.3 m/s for a standard linear controller, and motor saturation set the limit [4]. A damaged propeller loses thrust as radius to the fourth power [6], so a 10% shorter blade gives 34% less thrust. Adaptive control coped with up to 40 to 60% thrust loss on a vehicle with a thrust-to-weight ratio (T/W) of 2.5 [6]. Michieletto et al. proved that a standard six-rotor star layout cannot hover after any single rotor loss. Tilting rotors inward or outward, or moving to a Y layout, makes it robust. Tilting only to get full actuation (pushing in any direction without tilting the body) does not [8]. Their tilted hexarotor survived 23 repeated rotor failures [8].

*5. Detecting faults.* A Kalman filter on rotor speed, gyro and accelerometer data found ejected propellers in 30 to 130 ms, with no false alarms in 26 events. It costs 18 µs per step [5]. Using a scaled Mueller vehicle (0.6 kg, 10 cm arms), I estimate that a stopped rotor tilts the body 30° in about 97 ms at hover and in about 43 ms when the rotors push 5 g. During 30 to 130 ms of detection, the vehicle moves 0.3 to 1.3 m at 10 m/s. Hard hits saturate normal motion sensors [1], and the Bebop gyro hit its 2,000°/s limit after a rotor loss [5].

*6. What actually broke in tests.* Battery voltage collapsed under recovery current and reset the flight computer (a "brownout"). Contact-sensor solder joints cracked, and batteries slid out along their weak axis [3]. A tensegrity string snapped at 14.4 m/s [1]. In 152 civil drone accidents and incidents, equipment problems caused 64%, and about a third involved losing the radio link [17].

#### Cross-field ideas
- **Insect wings.** Wasps have a soft joint near the wingtip (the "costal break") that folds on impact and springs back. A robot wing with a copy of it had about 40% lower turning speed after a hit (median 1,205 vs 2,001°/s) and 77% lower early in the stroke. It stays stiff in normal flapping [9]. Buckling cut the peak twisting load by 32% in a model [11]. A wing lost about 20% of its tip after about 780,000 test collisions, roughly a bumblebee's lifetime [11], and clipping 22% of bumblebee forewing area cut peak acceleration by only 9% [10]. For us, propeller tips and guard rims should fold on impact and snap back, not break.
- **Car crumple zones.** At 56 km/h into a rigid barrier, cars stop in 91 to 113 ms with peaks of 37 to 46 g [12]. By my estimate that is a 14 to 17 g average over 0.7 to 0.9 m of crush. Cars survive because of stroke; we have centimetres, so we must cut speed.
- **Packaging drop tests.** NASA's 1967 manual picks a "design drop height" that minimises shipping cost plus (chance of a higher drop × damage cost), instead of guarding against every drop [14]. We should pick our design wall-hit speed from the map error statistics the same way.
- **Spacecraft fault management.** NASA defines time to criticality as the time a failure takes to spread to an unrecoverable effect, and treats response as a race against it [15]. A safe mode is a planned switch to smaller goals [15]. Our race is 40 to 100 ms.
- **Aircraft certification.** FAA AC 25.1309-1A says any single failure must be assumed on every flight and must not prevent safe flight. It says one design principle is rarely enough: combine redundancy, isolation, monitoring and checkability [16].

#### What this means for our vehicle
1. **Speed rule.** Inside the 30 cm uncertainty band, the planner keeps speed into the wall at 3 m/s or less (about 31 g with 3 cm stroke) and heading within 10° of walls at 10 m/s. The 33 m/s dash happens only in open air.
2. **Shell.** Use a stiff, near-spherical shell with 2 to 3 cm of elastic stroke between shell and core. Budget 15 to 25% of mass (90 to 150 g at 0.6 kg). Add low-friction rollers on the faces most likely to slide on walls.
3. **Touch sensing.** Fit 6 to 12 contact switches (about 20 to 40 g) and a 2 ms reflex. Each touch also measures a wall position for the map.
4. **Rotors.** Use 6 to 8 rotors with non-parallel, symmetry-breaking tilts [8] and an INDI-type controller. For 3 g of spare push after losing one rotor, T/W must be at least about 4.6 to 4.8 (simple thrust sum, estimate).
5. **Fault detection.** Compare commanded and measured speed for each motor using ESC (motor driver) rotor-speed data [5]. Design so that control does not wait for detection.
6. **Power and build.** Give the flight computer its own regulated supply and buffer capacitor so a motor current surge cannot reset it. Mount the battery strong axis forward, with positive retention. Use thread-locker or self-locking nuts, never split washers [18]. Before every flight, spin each motor and check its vibration [16].
7. **Safe-mode ladder.** Continue slower → drop the payload at the nearest reachable point → land → stop the motors if a person is close.

#### Your call
- **Design wall-hit speed.** 3 m/s gives a light shell and a cautious planner. 6 to 8 m/s needs a tensegrity-class shell (about 30% of mass) and costs acceleration.
- **Elastic or crushable layer.** Elastic survives repeated touches and testing. Crushable is lighter and does not bounce, but each piece works only once.
- **Four rotors or six to eight tilted.** A quad is lightest and simplest, but any rotor loss means spinning and probably mission loss. Tilted six or eight rotors add mass and parts, but survive one loss and give the push-in-any-direction agility we want.
- **Fixed or free-rotating shell.** A rotating shell stops wall friction from twisting the body, but adds mass (56 g gimbal on GimBall [2]) and bearings that wear.

#### Open questions
- Friction and bounce of our shell on concrete and rubble: measure on a drop rig.
- How solder joints, IMU and connectors take repeated 30 to 100 g hits: shaker and drop tests.
- How seven-of-eight rotor control behaves at 5 g with rotor wash interference.
- I found no measured failure rates for FPV parts (ESC burnout, connectors, bearings, wire fatigue). Recommendations 5 and 6 rest on test reports [3],[17] and judgment.

#### Sources
1. Zha et al., "Design and control of a collision-resilient aerial vehicle with an icosahedron tensegrity structure", https://arxiv.org/abs/2211.12045
2. De Petris et al., "Collision-tolerant Aerial Robots: A Survey", https://arxiv.org/abs/2212.03196
3. Bredenbeck et al., "A Tactile Feedback Approach to Path Recovery After High-Speed Impacts for Collision-Resilient Drones", https://arxiv.org/abs/2410.14249
4. Sun et al., "Incremental Nonlinear Fault-Tolerant Control of a Quadrotor With Complete Loss of Two Opposing Rotors", https://arxiv.org/abs/2002.07837
5. Strack van Schijndel et al., "Fast Fault Detection on a Quadrotor using Onboard Sensors and a Kalman Filter Approach", https://arxiv.org/abs/2102.06439
6. Mao et al., "From Propeller Damage Estimation and Adaptation to Fault Tolerant Control", https://arxiv.org/abs/2310.13091
7. Mueller and D'Andrea, "Stability and control of a quadrocopter despite the complete loss of one, two, or three propellers", https://core.ac.uk/download/357393712.pdf
8. Michieletto et al., "Fundamental Actuation Properties of Multirotors: Force-Moment Decoupling and Fail-Safe Robustness", https://automatica.dei.unipd.it/old/tl_files/utenti2/michieletto/08359200.pdf
9. Mountcastle et al., "An insect-inspired collapsible wing hinge dampens collision-induced body rotation rates in a microrobot", https://pmc.ncbi.nlm.nih.gov/articles/PMC6364632
10. Mountcastle et al., "Wing wear reduces bumblebee flight performance in a dynamic obstacle course", https://pmc.ncbi.nlm.nih.gov/articles/PMC4938054
11. Jankauski et al., "Insect Wing Buckling Influences Stress and Stability During Collisions", https://par.nsf.gov/servlets/purl/10330811
12. Locey et al., "Homogenization of Vehicle Fleet Frontal Crash Pulses from 2000-2010", https://pmc.ncbi.nlm.nih.gov/articles/PMC3503406
13. Khan et al., "Quasi-Static Axial Crushing Behaviour of Rectangular Foam-Filled CFRP-Aluminium Hybrid Composite Tubes", https://www.mdpi.com/2504-477X/9/12/676
14. NASA, "Transportation and Handling Shock and Vibration Design Criteria Manual" (1967), https://ntrs.nasa.gov/api/citations/19670029983/downloads/19670029983.pdf
15. NASA, "Fault Management Handbook" NASA-HDBK-1002 draft (first part read), https://nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf
16. FAA, "AC 25.1309-1A System Design and Analysis", https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25_1309-1A.pdf
17. Wild et al., "Exploring Civil Drone Accidents and Incidents to Help Prevent Potential Air Disasters", https://www.mdpi.com/2226-4310/3/3/22
18. NASA, "Fastener Design Manual" RP-1228, https://ntrs.nasa.gov/api/citations/19900009424/downloads/19900009424.pdf

### 21.11 The environment

#### Summary

Inside a damaged building our vehicle meets four problems at once: dust it raises itself, smoke and darkness, things its sensors cannot see (glass, mirrors, thin wires), and air that pulls it toward nearby surfaces. Voids inside rubble piles are usually too small and closed to fly into, so the realistic target is a standing or partly collapsed building. Measured wall, floor and ceiling forces reach only 2 to 4 rotor radii, but a small quadrotor's downwash still hits a floor 2.5 m below at about 4 m/s, far above the 0.2 m/s ground shear that starts loose grains moving. UAE heat at 50 C cuts air density, and thrust at fixed motor speed, by 13%; the bigger heat risk is a battery that is hot before launch.

#### Findings

**1. What responders found inside**

- **WTC 2001:** most voids were under 1 m across. Paper blocked robot cameras about 18% of run time, thermal cameras were useless because the rubble was hotter than a person, and search cameras melted in burning voids [Murphy 2004].
- **Surfside 2021:** drones (at least nine models, 304 mapping missions) worked outside and in the standing part. Responders asked for wider lighting, 360-degree obstacle sensing and upward cameras; thermal showed little because everything had the same temperature; victims were camouflaged by grey dust [Murphy et al. 2021]. Voids mapped from the air were 0.26 to 1.46 m high, had no surface entrance, were not connected, and lay over 6 m deep [Rao et al.].
- **Turkey 2023:** most windows stayed intact, so one team broke glass with a drone accessory to reach floors 2 to 12; the quake struck at 04:17, in darkness (self-reported case study) [BRINC].
- **Fukushima 2024:** drones about 20 cm square flew roughly 5-minute flights inside a reactor containment [TEPCO; DroneLife].
- **DARPA SubT (underground rescue contest):** propeller wash raised dust that bounced back and was "crippling" for sensing. Dropping lidar (laser scanner) points closer than 5 m with return intensity below 30 W/m² removed 99% of dust points. A drone still hit a thin metal rod: its occupancy grid (a 3D grid of full and empty cells) erased thin poles and cables when later rays passed beside them [Petrlík et al. 2023].

**2. Air near surfaces** ($R$ = rotor radius)

- Ceiling effect (a rotor pulled up toward a ceiling) fades by about $2R$. Ground effect on a quadrotor peaks near $4R$, and at $1.5R$ to $2R$ lift dips below normal because the wash recirculates, looping back into the rotors [Conyers 2019].
- Wall suction on a 66 mm ducted rotor: 0.25 N at 1 cm, 0.08 N at 4 cm, zero beyond 13.2 cm; up to 10% of weight on the 1 kg vehicle [Yang et al. 2025].
- Tunnels: a 0.40 m, 1.23 kg quadrotor in a 0.6 m tunnel (10 cm clearance per side) never failed up to 2.0 m/s but hit the wall in 10 to 60% of runs at 2.1 to 2.5 m/s; below 1 m/s its own recirculating air shook it; an expert pilot crashed a DJI FPV drone in both test pipes [Wang et al. 2022]. Near floor and ceiling a 1.05 kg vehicle felt 1.3 to 1.4 N of vertical push, against 0.5 N at mid-height [Qiang et al. 2026].
- Clutter at speed: an 890 g quadrotor succeeded in 100% of forest runs up to 5 m/s, 80% at 7 m/s and 60% at 10 m/s, failing mostly near openings under 1 m wide [Loquercio et al. 2021].

For an assumed design point (0.45 kg, four 3-inch rotors, $R$ = 3.8 cm, motor spacing $l$ = 13 cm) these zones are thin: ceiling 8 cm, floor and walls 15 cm. All measured data stop at 2.5 m/s.

**3. Dust we make ourselves**

Hover downwash from momentum theory, and its decay below the vehicle as a turbulent jet [Bauersfeld et al. 2024]:

$$U_H=\sqrt{\frac{mg}{2\rho\pi r^2N}},\qquad U_C(s)=U_H\,\frac{10.11}{s/l+5.817}\quad(s>2.5\,l)$$

For our design point $U_H \approx 10$ m/s, falling to 7.5 m/s at 1 m below and 4.0 m/s at 2.5 m. Loose grains start moving at a ground stress near 0.05 N/m², a friction velocity (speed scale of shear at the ground) of $u_*=\sqrt{\tau/\rho}\approx0.2$ m/s, lowest for 75 to 100 µm grains; finer dust is knocked loose by these hopping grains [Kok et al. 2012]. So hovering anywhere in a normal room will lift settled dust (estimate). It then falls slowly: by Stokes' law, $v_s=\rho_p g d^2/(18\mu)$, a 10 µm grain needs 5.5 minutes to fall 2.5 m, a 2 µm grain over 2 hours. WTC dust was mostly over 53 µm, with 0.9 to 2% of mass under 2.5 µm, fibrous and alkaline [Lioy et al. 2002].

Two edge cases. In fast forward flight the wake tilts back: at 10 m/s it reaches a floor 1 m below about 1.3 m behind us, at 20 m/s about 4 m behind, so we outrun our dust. Hard braking does the opposite: at 5 g the jet, about $\sqrt5\,U_H \approx 22$ m/s, points forward into our camera view and onto the person.

**4. Smoke, darkness, glass**

Visibility $V$ relates to the extinction coefficient $\sigma$ (light lost per metre) by $V=K/\sigma$, $K\approx2.3$. In fire tests, lidar weakened at 4 to 5 m visibility and failed at 1 m; visible cameras failed near 1 m. Long-wave infrared (LWIR, thermal) stereo stayed within 2% and 26 GHz radar within 6% below 1 m visibility; sonar erred 20% in hot smoke [Starr 2016]. Sound speed rises 5% from 20 C to 50 C. Lidar sees glass only when hitting it nearly head-on; reflections create ghost points [Tibebu et al. 2021].

**5. UAE climate**

Measured: 49.8 C at Al Dhafra on 24 June 2026 [Khaleej Times, NCM]; Abu Dhabi mean temperature 35.5 C in July, 36.0 C in August [JMA]; average maximum humidity 72% in August [NCM via The National]. Every Gulf coastal station has a 99.9th-percentile wet-bulb temperature (lowest temperature evaporation can reach) above 31 C [Raymond et al. 2020].

Density of humid air, and propeller laws:

$$\rho=\frac{p-e}{R_dT}+\frac{e}{R_vT},\qquad T=C_T\rho n^2D^4,\qquad P=C_P\rho n^3D^5$$

($R_d$ = 287, $R_v$ = 461.5 J/(kg K), $e$ = vapour pressure). So thrust at fixed rpm $\propto\rho$, at fixed power $\propto\rho^{1/3}$, and hover power $\propto\rho^{-1/2}$.

| Case (pressure estimated) | ρ (kg/m³) | Thrust, fixed rpm | Thrust, fixed power | Hover power |
|---|---|---|---|---|
| 15 C dry, 1013 hPa | 1.225 | 100% | 100% | 100% |
| 35.5 C, dew point 25 C | 1.115 | 91% | 97% | 105% |
| 40 C, dew point 30 C (coast) | 1.095 | 89% | 96% | 106% |
| 50 C, dew point 10 C | 1.068 | 87% | 95.5% | 107% |

A thrust-to-weight ratio of 6 at 15 C becomes 5.2 at 50 C; peak level braking ($\sqrt{TWR^2-1}$) falls from 5.9 g to 5.1 g.

A high-power cell (Molicel P45B) discharges at up to 60 C ambient, with an 80 C surface limit [Molicel]. My estimate of resistive heat in a 10 s sortie (6S pack, 24 mΩ, 400 W average plus a 2 s burst at 1.2 kW) is 200 J, only +2.7 C in a 75 g pack. Heat soak before launch is the danger: Army testing uses 60 to 71 C for hot operation and storage [TOP 1-2-621], while the Elios 3 standard battery is rated only to 40 C [Flyability]. Magnet grades: N 80 C, H 120 C, SH 150 C [Supermagnete]. Army sand tests blow 150 to 850 µm quartz at 18 m/s and 1.1 to 2.2 g/m³, and dust (median 20 µm) at 10.6 g/m³; failures include abrasion, seal penetration, "binding, clogging or seizure of moving parts", plugged cooling holes and static discharge [TOP 1-2-621].

#### Cross-field ideas

1. **Firefighting smoke science** [Starr 2016]: pick the wavelength, not more pixels. 1 m of visible-light visibility is over 20 m in the far infrared.
2. **Desert soil physics plus jet fluid mechanics** [Kok et al. 2012; Bauersfeld et al. 2024]: our wash decays only as $1/s$, while the ground releases grains at 0.2 m/s. Never hover low; keep moving.
3. **Bat flight in clutter** [J. Exp. Biol. 2014]: big brown bats at 3.4 to 5 m/s reacted about 1 m (0.27 to 0.44 s) before a wire obstacle. The rule is a fixed reaction time: at 10 m/s we need 2 to 3 m of look-ahead, close to our 1.8 m stopping distance at 4 g.
4. **Bird body awareness** [Schiffner et al. 2014]: budgerigars folded wings only when a gap was 6% narrower than their wingspan, decided about 22 cm ahead, and touched in 8% of narrow passes. A vehicle that knows its exact outline, and can fold, can take 80 cm doors fast.
5. **Mine rescue and military desert testing** [Petrlík et al. 2023; TOP 1-2-621]: intensity filtering removes self-made dust from lidar almost for free, and Army test methods give a ready sand, dust and heat recipe.
6. **Climate and body heat** [Raymond et al. 2020; Murphy 2004]: in a 45 to 50 C room, skin (low to mid 30s C) can be cooler than the walls, so thermal contrast fades or flips, as at WTC and Surfside.

#### What this means for our vehicle

1. Design air temperature 50 C; size propulsion for 87% of sea-level thrust (15% margin).
2. Carry vehicles in a shaded, ventilated box at 30 to 35 C: under the 60 C battery limit but above the coastal dew point (my estimate 26 to 29 C, from 72% humidity at 32 to 35 C), so lenses do not fog. Refuse launch above about 50 C cell temperature (estimate).
3. SH magnets, shielded bearings treated as consumables, and the TOP 1-2-621 test before field use.
4. Radar plus a small LWIR camera as the layer that works blind; lidar with the SubT intensity filter; lights away from the camera axis to cut glare off dust (my reasoning); one upward view.
5. Indoor speed cap about 10 to 15 m/s. Stopping distance $d=v\,t_{lat}+v^2/(2a)$, with 50 ms latency and 4 g, is 1.8 m at 10 m/s, 6.1 m at 20 m/s, 15.5 m at 33 m/s, so 33 m/s fits only outdoors or long straight corridors.
6. Aerodynamic pull vanishes beyond about 15 cm for 3-inch rotors, so the real margin is tracking error: keep 15 cm plus measured error around the exact outline.
7. Brake early and gently with a climb or sideways part, and release the payload from 1 to 2 m instead of hovering over the person (jet 1 m below: 7.5 m/s).
8. A light cage or bumper (Elios 3 survives 2 m/s frontal hits), finer map cells near the path, and a glass-breaking nose if windows are the entry.
9. Scope: standing and partly collapsed buildings; closed rubble voids belong to snake robots and dogs.

#### Your call

1. **Truck storage:** cooled box (cost, power) or shade only (risk of a 60 to 71 C soak).
2. **Indoor speed cap:** 10 to 15 m/s (published success 60 to 100%) or 20+ m/s (saves 1 to 2 s; stopping distance passes 6 m).
3. **Blind sensing:** radar plus LWIR adds tens of grams (estimate) but works in smoke and dust; camera plus lidar is lighter and fails at 1 m visibility.
4. **Open rotors or ducts and cage:** ducts guard against glass, wires and sand but add mass and wall suction (up to 10% of weight).
5. **Delivery:** hovering to place is precise but blinds us and blasts the person; dropping from 1 to 2 m is gentler but less precise.

#### Open questions

- Nobody has measured wall, floor or ceiling forces above 2.5 m/s; we need tests at 10 to 30 m/s.
- Does the trucks' radio map see glass? Plain glass may look like an opening. I could not check radio loss through metal-coated (low-emissivity) glass before my search budget ran out.
- Dust load in the first minutes after a concrete collapse in UAE conditions.
- Stairwell drafts in sun-heated buildings (stack effect): no data found.
- Bearing life under 150 to 850 µm quartz at our rpm.

#### Sources

- Wang, Xu, Zhang, Shen, "Neither Fast Nor Slow: How to Fly Through Narrow Tunnels" (RA-L 2022): https://arxiv.org/abs/2201.03312
- Qiang et al., "Disturbance-Aware Flight for Aerial Robots in Narrow Space" (2026): https://arxiv.org/abs/2607.17476
- Conyers, "Empirical Evaluation of Ground, Ceiling, and Wall Effect for Small-Scale Rotorcraft" (PhD thesis, Univ. of Denver, 2019): https://digitalcommons.du.edu/etd/1570
- Yang et al., "Wall Inspector: Quadrotor Control in Wall-proximity Through Model Compensation" (2025): https://arxiv.org/abs/2509.21496
- Bauersfeld et al., "Robotics meets Fluid Dynamics: A Characterization of the Induced Airflow below a Quadrotor as a Turbulent Jet" (RA-L 2024): https://arxiv.org/abs/2403.13321
- Loquercio et al., "Learning High-Speed Flight in the Wild" (Science Robotics 2021): https://arxiv.org/abs/2110.05113
- Petrlík et al., "UAVs Beneath the Surface: Cooperative Autonomy for Subterranean Search and Rescue in DARPA SubT" (2023): https://arxiv.org/abs/2206.08185
- Rao, Murphy, Merrick, Choset, "Analysis of Interior Rubble Void Spaces at Champlain Towers South Collapse": https://par.nsf.gov/servlets/purl/10385226
- Murphy, "Trial by Fire" (IEEE Robotics and Automation Magazine 2004): https://student.cs.uwaterloo.ca/~cs492/papers/trial.pdf
- Murphy et al., "How Robots Helped Out After the Surfside Condo Collapse" (IEEE Spectrum 2021): https://spectrum.ieee.org/building-collapse-surfside-robots
- BRINC, Turkey earthquake mission page: https://brincdrones.com/mission/turkey-earthquake/
- TEPCO, Unit 1 PCV drone investigation (14 March 2024): https://www.tepco.co.jp/en/hd/decommission/information/newsrelease/reference/pdf/2024/reference_20240314_01-e.pdf
- DroneLife, Liberaware IBIS at Fukushima (2024): https://dronelife.com/2024/05/30/liberawares-ibis-drone-surveys-unexplored-fukushima-nuclear-site/
- Flyability Elios 3 technical specifications: https://mfe-is.com/wp-content/uploads/2026/11/flyability-elios-3-technical-specifications.pdf
- Starr, "Rangefinding in Fire Smoke Environments" (PhD thesis, Virginia Tech, 2016): https://vtechworks.lib.vt.edu/items/d7fdffcf-494d-40bb-a54a-6315de467ef3
- Tibebu et al., "LiDAR-Based Glass Detection for Improved Occupancy Grid Mapping" (Sensors 2021): https://pmc.ncbi.nlm.nih.gov/articles/PMC8038001/
- Kok et al., "The physics of wind-blown sand and dust" (Rep. Prog. Phys. 2012): https://arxiv.org/abs/1201.4353
- Lioy et al., "Characterization of the dust/smoke aerosol that settled east of the WTC" (Environ. Health Perspect. 2002): https://pmc.ncbi.nlm.nih.gov/articles/PMC1240917
- US Army, TOP 1-2-621 "Outdoor Sand and Dust Testing" (2009): https://apps.dtic.mil/sti/tr/pdf/ADA500010.pdf
- Molicel INR-21700-P45B datasheet: https://www.kronium.cz/uploads/p45b-datasheet.pdf
- Supermagnete, "Maximum operating temperature": https://www.supermagnete.de/eng/magnetism/Maximum-operating-temperature
- Raymond, Matthews, Horton, "The emergence of heat and humidity too severe for human tolerance" (Science Advances 2020): https://pmc.ncbi.nlm.nih.gov/articles/PMC7209987
- JMA climate normals, Abu Dhabi International Airport: https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=41217
- Khaleej Times, highest temperature 24 June 2026: https://www.khaleejtimes.com/uae/weather/highest-temperature-june-24-2026
- The National, UAE humidity explained: https://www.thenationalnews.com/uae/environment/why-does-it-feel-so-much-hotter-humidity-in-the-uae-explained-1.884372
- Schiffner et al., "Minding the gap: in-flight body awareness in birds" (Frontiers in Zoology 2014): https://frontiersinzoology.biomedcentral.com/track/pdf/10.1186/s12983-014-0064-y
- "Echolocation behaviour of the big brown bat (Eptesicus fuscus) in an obstacle avoidance task of increasing difficulty" (J. Exp. Biol. 217(16), 2014): https://cob.silverchair.com/jeb/article/217/16/2876/13796/Echolocation-behaviour-of-the-big-brown-bat

### 21.12 Safety, rules and ethics

#### Summary

As of 10 December 2026 I found no GCAA document that cancels the drone suspension: the latest issue I could read (Issue 03, 27 April 2026) still bans drone flights, and only industry reports say commercial flying restarted on 30 June 2026. Even after a full reopening, our vehicle cannot fly as "recreational" (it is home-built and carries goods), so an outdoor demo needs an experimentation permit sponsored by ADU. No UAE text I read covers flight inside a closed lab, but federal law also licenses the *design and manufacture* of drones, which needs a written answer. At 120 km/h our vehicle carries 280 to 610 J, about 20 to 40 times the US "safe over people" limit, and its battery stores over 100 times more energy, so nets, low indoor speeds and battery discipline matter most.

#### Findings

**1. The suspension (the hardest question).** Issue 03 (27 April 2026) suspends all approvals for commercial and recreational drones, light sport aircraft and balloons, bans flying them, and says GCAA will issue no new approvals. Only "specialised operations" (Part SPO) were removed from its scope; anything else needs a written GCAA exemption (contact: P&R@gcaa.gov.ae). Safety Alert 2026-02 (2 May 2026) restored normal air traffic but does not mention drones. A Dubai drone dealer (GNSS.ae, 2 July 2026) and a drone company blog (SkyKnight) report DCAA and GCAA notices allowing operations from 30 June 2026, but link no GCAA document. A traveller guide updated 2 October 2026 found no official word on recreational flying. A later GCAA issue may exist that I could not open. **Status: commercial probably resumed; recreational and research unconfirmed.**

**2. Why our vehicle is not "recreational".** GCAA CAR-UAR Issue 04 (3 September 2025) requires: pilot 18+ and UAE resident, registration on the UAE Drones platform with UAE Pass, a certificate from a GCAA-approved training centre, a MOIAT (Ministry of Industry) product statement for the drone, remote ID (a radio "licence plate"), app flight approval, daylight, line of sight, under 5 kg and 400 ft, no crowds. It bans carrying goods, modifying the drone and fitting cameras. Our vehicle breaks at least three of these. Other uses have separate rules, including experimentation (CAR-UAEX) and demonstration (CAR-UAD). GCAA has said (NPA 2022-11 responses) that testing can fall under either, and that dangerous goods can be approved for experiments after a GCAA risk assessment. I could not open the UAEX text.

**3. Federal law.** Federal Decree-Law No. 26 of 2022 permits "scientific, research and experimental" use, but bans without a licence: flying, fitting cameras, modifying, and designing or manufacturing drones (Art. 9). Fines: AED 50,000 to 500,000 for flying without a permit (Art. 16); AED 100,000 to 2,000,000 for unlicensed design or manufacture (Art. 17); up to 5 years' prison for flying in restricted areas (Art. 18). It never mentions indoor flight.

**4. Emirates.** Abu Dhabi (including Al Ain): DMT Administrative Decision No. 48 of 2024 (5 April 2024) covers all drones and drone activities, including design and training, and DMT issues the permits. Dubai: Law No. 4 of 2020 needs a DCAA licence for any drone activity and has a "scientific and research" category. **Precedent:** on 26 November 2025 DCAA gave the University of Dubai the first campus permit for drone training, testing and research zones.

**5. Radio (TDRA).** TDRA's UAS radio regulations v3.0 (dated 1 June 2026, reported July 2026) put short-range control, telemetry and video under a "class authorisation" (a general permission, no personal licence) within power limits; dedicated command bands need a UAS authorisation. I could not read the v3.0 tables. The 2018 v1.0 allowed 100 mW e.i.r.p. (radiated power) for model control at 2.4 and 5.8 GHz; the short-range device rules v4.0 (2020) allow general devices only 10 mW (2.4 GHz) and 25 mW (5.8 GHz). Wall-penetrating radar also falls under class authorisation.

**6. Physical hazards.** Kinetic energy is $E=\tfrac12 mv^2$. Mass below includes a 0.2 kg payload.

| Mass | 3 m/s | 10 m/s | 19 m/s | 33.3 m/s (120 km/h) |
|---|---|---|---|---|
| 0.5 kg | 2 J | 25 J | 90 J | 278 J |
| 1.1 kg | 5 J | 55 J | 199 J | 611 J |

- **Limits:** US Part 107 allows flight over people if injury stays below an 11 ft-lb (14.9 J) rigid impact (Category 2) or 25 ft-lb (33.9 J, Category 3), with no exposed blades that can cut skin. EU class C1 needs under 80 J or under 900 g, top speed 19 m/s. For 1.1 kg to stay under 14.9 J: $v=\sqrt{2E/m}=5.2$ m/s.
- **Force:** 250 to 410 g drones hitting at 3 to 4 m/s gave 84 to 230 N peaks, and mass mattered most (Mili et al., 2026). ISO/TS 15066 (robots beside people) limits: face 65 N, chest 140 N.
- **Blades:** sharp edges cut pig-skin surrogates at energies as low as 0.78 J (Kirschner et al., 2026). My rough estimate for one 5-inch, 4 g propeller at 30,000 rpm: about 27 J of spin energy, 200 m/s tip speed (assumed values).
- **Stopping:** at 33.3 m/s and 5 g braking, $d=v^2/2a=11.3$ m. Cutting motors 3 m up still lets it fly up to 26 m (no drag): a kill switch makes a fast vehicle unguided, not stopped.
- **Battery:** a 4S 1500 mAh LiPo stores 22 Wh = 80 kJ, about 130 times the top kinetic energy.
- **CO2:** a 16 g cartridge makes 8.9 L of gas, only 62 ppm in a 144 m³ lab. A 2.27 kg refill cylinder leaking there gives about 8,800 ppm, above the 5,000 ppm workplace limit; CO2 is 1.5 times heavier than air and pools low (NIOSH). OSHA 1910.101 requires cylinder inspection and handling per CGA P-1.

#### Cross-field ideas

1. **Aviation safety management (US 14 CFR Part 5).** Four parts (policy, risk management, assurance, promotion), one accountable executive, a confidential no-blame reporting channel, and new risk analysis for every change. Use: name an accountable supervisor, keep a near-miss log, redo the hazard table after each hardware change.
2. **Drone ground-risk scoring (JARUS SORA, via Habibi et al.).** SORA rates ground risk by size and energy: a vehicle under 1 m and 700 J over a "controlled ground area" (fenced, crew only) gets the lowest class, 1; over a populated area it scores 4. A Luxembourg university got a campus permit with a 30 m tether, barricades, two observers and a termination switch: a template for us.
3. **Medical device risk (ISO 14971, via Odaibo; MammoBot, Stefanakos et al.).** ISO 14971 separates hazard, hazardous situation and harm, fixes acceptance criteria first, verifies each control, and defines "reasonably foreseeable misuse", which fits our dual-use risk. MammoBot applied five guidewords (omission, commission, early, late, wrong value) to each step, found most hazards came from timing, and required a stop path independent of the user interface. We can do the same for arming, kill switch, gas valve and payload release.
4. **Drone racing in Abu Dhabi (A2RL 2025, Bahnam et al.).** A 966 g racer reached 28 m/s in a 100 × 30 m hall. The fastest controller finished 1 of 4 real flights; the most reliable 38 of 43. Accelerometers saturated past 16 g and caused crashes. So at our speed, plan for crashes and pick sensors with range to spare. I could not open a racing league rulebook.
5. **Dual-use publishing (Shevlane and Dafoe).** Publishing helps attackers most when they could not find the idea alone, can apply it easily, and no defence exists. Their test: "what decision would I want rolled out across the whole field?" Radio sensing can reveal location, habits and identity (Sun et al.).

#### What this means for our project

- **Stage it** (Jiang et al.): simulation, then a netted indoor cage at low speed, then a permitted fenced outdoor area. The safety radius $S=vT_q+\tfrac32\tfrac{v^2}{a}+C$ (Mili et al.) is about 37 m at 33 m/s, so 120 km/h is an outdoor-only test.
- **Indoor cap 5 m/s** with ducted propellers until the net is proven with a dummy of equal mass.
- **Gas:** small sealed cartridges only, no refill cylinders in small rooms, CO2 alarm at floor height.
- **Ethics:** rescue-only use policy; ISO 14971 misuse table; publish physics and simulations, hold back ready-to-run person-tracking code; no data on real people without ethics approval.

**Lab test checklist**

1. Signed test plan: top speed, hazard table, abort rules.
2. Two people minimum (pilot, safety officer); three with gas.
3. Cage closed, door sign up, nobody inside, eye protection outside.
4. Fire-safe battery box, extinguisher type agreed with ADU safety office, first aid kit.
5. Propellers uncracked and tight; payload and cartridge secured.
6. Battery not swollen, voltage checked, warm packs rested.
7. Props off: test arming switch, hardware kill switch (independent of the flight computer), link-loss cutoff; radio power within TDRA limits.
8. Start at hover; raise speed one step after three clean runs.
9. Safety officer holds the kill switch throughout and calls "clear" before arming.
10. Abort on link warning, odd noise, vibration, person near the net, battery alarm.
11. Batteries into the box to cool, never charged unattended; log flights and near misses.

**Who to contact:** ADU lab safety office, research ethics committee and engineering dean (confirm office names); GCAA at P&R@gcaa.gov.ae (suspension, exemption, UAEX), accidents to aai@gcaa.gov.ae or +971 50 641 4667; DMT for Abu Dhabi and Al Ain permits; DCAA only for Dubai; TDRA for radio. Possible local adviser: Sami Haddadin (MBZUAI), injury-database co-author.

#### Your call

1. **Indoor speed cap (5 m/s):** keeps impacts near 15 J, but no high-speed data until an outdoor permit.
2. **Permit route:** an ADU-sponsored GCAA and DMT application is slow; staying indoors avoids it but rules out a campus demo.
3. **CO2 jets now or later:** sharp kicks versus a pressure hazard, dust and extra approval. I suggest fans first.
4. **Ducts:** protect people and blades, but add mass and drag at 120 km/h.
5. **Lower mass:** cuts impact force most, but limits battery and payload.
6. **Publishing:** full release spreads rescue use faster; staged release lowers misuse.

#### Open questions

- Has GCAA reissued or cancelled Safety Decision 2026-03 after 27 April 2026?
- Is a closed lab "airspace" under UAE law?
- Does a university prototype need the Art. 9 design and manufacture licence?
- What are the TDRA v3.0 power limits and CAR-UAEX requirements? Does ADU hold any GCAA or DMT approval?

#### Sources

- GCAA Safety Decision 2026-03 Issue 03: https://www.gcaa.gov.ae/en/epublication/EPublications/Safety%20Decisions/2026/2035-SAFETY%20DECISION%202026-03%20-%20TEMPORARY%20SUSPENSION%20OF%20UNMANNED%20AIRCRAFT%20SYSTEMS%20DRONES%20LIGHT%20SPORT%20AIRCRAFT%20AND%20BALLOON%20-%20ISSUE%2003.pdf
- GCAA Safety Alert 2026-02: https://www.gcaa.gov.ae/en/epublication/EPublications/Safety%20Alerts/SAFETY%20ALERT%202026-02%20-%20RETURN%20TO%20NORMAL%20OF%20OPERATIONS%20WITHIN%20THE%20UAE%20FIR%20-%20ISSUE%2001.pdf
- GCAA CAR-UAR Issue 04: https://www.gcaa.gov.ae/en/epublication/EPublications/Civil%20Aviation%20Regulations%20(CARs)/EMERGING%20TECHNOLOGIES/UNMANNED%20AIR%20SYSTEMS%20(UAS)/CAR-UAR%20-%20UNMANNED%20AIRCRAFT%20UA%20RECREATIONAL%20FLIGHTS%20-%20ISSUE%2004.pdf
- GCAA CRD to NPA 2022-11: https://www.gcaa.gov.ae/en/epublication/NPAResponseAttachment/NPA%202022-11%20(CRD-2-3-5-6-8).pdf
- Federal Decree-Law No. 26 of 2022: https://uaelegislation.gov.ae/en/legislations/1587/download
- u.ae, Aviation safety: https://u.ae/en/information-and-services/justice-safety-and-the-law/aviation-safety
- Abu Dhabi Media Office, DMT drone regulations: https://www.mediaoffice.abudhabi/en/transport/department-of-municipalities-and-transport-issues-regulations-on-use-of-unmanned-aerial-vehicles-in-abu-dhabi/
- Dubai Media Office, Law No. 4 of 2020: https://www.dmi.gov.ae/content/corporate/en-ae/programs/41/DronesActivityLaw.html
- Zawya, DCAA test zone at University of Dubai: https://www.zawya.com/en/press-release/government-news/dcaa-authorises-dedicated-uav-training-and-testing-zone-at-university-of-dubai-oytdvrr1
- Al Khaleej, same permit (26 Nov 2025): https://www.alkhaleej.ae/2025-11-26/%D8%AC%D8%A7%D9%85%D8%B9%D8%A9-%D8%AF%D8%A8%D9%8A-%D8%B3%D8%A7%D8%AD%D8%A9-%D9%84%D9%84%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8-%D9%88%D8%A7%D8%AE%D8%AA%D8%A8%D8%A7%D8%B1-%D8%AA%D9%82%D9%86%D9%8A%D8%A7%D8%AA-%D8%A7%D9%84%D9%85%D8%B3%D9%8A%D8%B1%D8%A7%D8%AA-6195741/%D8%A7%D9%84%D8%AA%D8%B1%D8%A8%D9%8A%D8%A9-%D9%88%D8%A7%D9%84%D8%AA%D8%B9%D9%84%D9%8A%D9%85/%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1-%D8%A7%D9%84%D8%AF%D8%A7%D8%B1
- GNSS.ae, UAV operations resume in Dubai: https://gnss.ae/uav-operations-resume-in-dubai-what-the-lifting-of-flight-restrictions-means-for-the-industry/
- SkyKnight, ban lifted: https://skyknight.ae/blog/dcaa-gcaa-ban-lifted-dubai-2026/
- Drone-traveller, UAE drone laws: https://drone-traveller.com/drone-laws-united-arab-emirates/
- TDRA UAS radio regulations v1.0 (CEPT copy): https://cept.org/documents/wg-fm/44626/fm_cg_drones-18-18_uas-regulations-v-1_0_en-uae
- Gulf News, TDRA radio rules update: https://gulfnews.com/business/aviation/uae-updates-rules-on-radio-frequencies-used-by-air-taxis-and-delivery-drones-1.500613071
- TechAfrica News, TDRA v3.0: https://techafricanews.com/2026/07/21/uae-expands-regulatory-oversight-of-drone-communications-with-new-tdra-framework/
- TDRA UWB and SRD regulations v4.0: https://ib-lenhardt.com/assets/pdf/archive/UWB_and_SRD_Regs_V4.0.pdf
- 14 CFR 107 Subpart D: https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-D
- 14 CFR Part 5: https://www.ecfr.gov/current/title-14/chapter-I/subchapter-A/part-5
- 29 CFR 1910.101: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-H/section-1910.101
- EASA class C1 requirements: https://www.easa.europa.eu/en/easy-access-rules/d0593e/ERULES-1963177438-15500
- NIOSH Pocket Guide, carbon dioxide: https://www.cdc.gov/niosh/npg/npgd0103.html
- Mili et al., From Bench to Flight (2026): https://arxiv.org/abs/2602.05922
- Kirschner et al., Energy-Based Injury Protection Database (2026): https://arxiv.org/abs/2602.20362
- Habibi et al., On SORA for High-Risk UAV Operations (2023): https://arxiv.org/abs/2303.02053
- Jiang et al., Autonomous Drone Testing Pipeline (2025): https://arxiv.org/abs/2506.11400
- Bahnam et al., MonoRace (2026): https://arxiv.org/abs/2601.15222
- Odaibo, ISO 14971 for AI/ML SaMD (2021): https://arxiv.org/abs/2109.07905
- Stefanakos et al., Hazard Management in Robot-Assisted Mammography (2026): https://arxiv.org/abs/2604.05749
- Shevlane and Dafoe, Offense-Defense Balance of Scientific Knowledge (2020): https://arxiv.org/abs/2001.00463
- Sun et al., SoK: Secure Human-centered Wireless Sensing: https://arxiv.org/abs/2211.12087

### 21.13 Making it

#### Summary

The best simulator for your PC is a small Python 6-DoF model you write yourself (6-DoF: it can move and turn along all three axes), connected to ArduPilot's software-in-the-loop mode (SITL: the real flight code runs on the PC against simulated physics). Isaac Sim, Isaac Lab and Aerial Gym are blocked by your RTX 5060, your 8 GB of video memory or WSL2. The public Agilicious repository is documentation only; the code needs approval from Zurich. A simulated mission by 18 December and a first hover in a net by 24 December are realistic if you buy the parts in the UAE this week.

#### Findings

**1. Simulators on an RTX 5060, 8 GB, 16 GB RAM, WSL2**

| Simulator | Runs on your PC? | Custom vehicle or jets? | Verdict |
|---|---|---|---|
| Your own Python model | Yes, CPU only | Yes. Each rotor or jet is one column of an allocation matrix (the table that turns single thrusts into total force and twist) | Start here |
| ArduPilot SITL + JSON link | Yes. Your physics code swaps data with SITL over a local network port | Yes. The 6DoF frame (`FRAME_CLASS 16`) gives each motor roll, pitch, yaw, throttle, forward and sideways factors in a small script. The link passes 16 output channels, so spare ones can stand for jet valves (my inference) | Second layer |
| PX4 SITL + Gazebo | Yes, on Ubuntu 22.04 or 24.04, with software-emulated graphics | Not described in the docs I read | Fine for a plain quad |
| Agilicious simulator | Only after Zurich approves access. ROS 1 (robot software framework) inside Docker (a packaged Linux setup) | Quad models. A new vehicle needs new C++ code | Request now, do not wait |
| Flightmare | Docker image is Ubuntu 18.04 with ROS Melodic. Last listed update 2020 | No. The X-quad layout is fixed in the code | Skip |
| Aerial Gym | No. Built on Isaac Gym Preview 4, which has no GPU code for RTX 50-series chips, and NVIDIA will not update it | Yes | Read its ideas only |
| Isaac Sim / Isaac Lab | No. Minimum 16 GB video memory and 32 GB RAM. NVIDIA says WSL2 is unsupported | Yes | Skip |
| AirSim / Colosseum | AirSim closed in 2022. Colosseum archived on 11 July 2026 | Not documented | Skip |

PX4 does not list Ubuntu 26.04, so add Ubuntu 24.04 as a second WSL distro.

**2. What Agilicious contains**

- The public repo has a README, web docs, a Docker launch script and citation files. The code (agilib, agiros) is behind an access form. The license covers academic, non-commercial use only, comes with no support, and forbids sharing with other groups. The paper says GPL v3 open source, but the repo's license page says otherwise.
- The hardware docs name eight parts, with no prices, wiring diagram, assembly steps or mount CAD. Docs and paper even name different parts (T-Motor F7 against BrainFPV Radix flight controller).
- The AgIRoM team had to request the purchase list; the Betaflight settings (Betaflight: the common hobby flight-controller firmware) sit inside the gated code. They swapped the 2017 Jetson TX2 for an Orin NX and compiled an old RealSense library for the discontinued T265 camera.

**3. Numbers that set the design.** Agilicious weighs 750 g and makes 4 × 9.5 N of continuous static thrust:

$$\text{thrust-to-weight} = \frac{38\ \text{N}}{0.75 \times 9.81\ \text{N}} \approx 5.2$$

Its Jetson TX2 weighs 154 g, about the same as your payload. So a build with no Jetson, carrying 150 g, comes to about 760 g and keeps a ratio near 5.1 (my mass estimate). The paper measured latency (command to thrust) at 35 ms with its own firmware, 40 ms with Betaflight and 75 ms with off-board control over radio. At 33 m/s:

$$d = v\,t = 33 \times 0.040 \approx 1.3\ \text{m}, \qquad 33 \times 0.075 \approx 2.5\ \text{m}$$

So the fast leg needs on-board control. Braking from 33 m/s at 4 g takes $v^2/2a \approx 13.9$ m. The vehicle carries 408 J at 33 m/s but 38 J at 10 m/s, so keep lab speeds low. The paper's simulator matched real tracking error within 1%.

**4. Build reality.** Oscar Liang says a first build takes "hours, or even days". Check for shorts with a multimeter and fit a smoke stopper (a plug that cuts power on a short) before the first battery. Solder power wires at about 450 °C and signal wires at 380 °C. Test motors with props off. The Georgia Tech guide calls reversed motor direction the main setup error. AgIRoM adds: cross RX to TX, never paste a whole settings dump, fly inside a net with a kill switch. My first-timer estimates: soldering 4 to 8 h, Betaflight setup 2 to 4 h, 3 to 4 working days from parts to hover, a crash every 2 to 3 flights in week one. Spares: four prop sets, one motor, one arm, two XT60 battery plugs.

**5. Buying in the UAE.**

- Besomi has stores in Dubai and Abu Dhabi and delivers in 2 to 3 days (AED 22, free over AED 50). Many items are quote-only.
- RC Corner has the Tattu R-Line 6S 1300 mAh (6S: six cells in series) in stock at AED 209 before VAT.
- A used GEPRC Taker F405 65A stack was on dubizzle in Dubai for AED 380.
- AliExpress Choice takes 5 to 14 days, standard 15 to 45, with fewer options for lithium batteries.
- The GCAA (UAE aviation authority) lifted its hobby ban in January 2025 only for registered pilots with an accredited training certificate; Dubai kept its ban then. Fly indoors in December.

#### Cross-field ideas

- **Formula SAE design log** (student race-car contest; University of Georgia paper): every decision was logged with its reason, and judges scored the log. Keep one; the process becomes an output.
- **Coupon test:** they soaked fiberglass samples in gasoline for 32 days (half the material was lost) before choosing a tank material. Yours: thrust-test one motor and prop before buying four.
- **Packaging failure:** their first intake stopped fitting after the frame changed. Carry a cardboard mockup with payload through an 80 cm door before buying a frame.
- **Imperial Formula Racing:** engine-rig and track runs found problems their simulation missed. Plan a day to fit the sim to flight logs.
- **NASA V-model** (Systems Engineering Handbook; design top-down, test bottom-up): catch errors at the lowest level of assembly, and "test as you fly, fly as you test". Qualification happens once per design, acceptance on every unit: the thrust stand is your qualification, a 5-minute props-off check after each repair your acceptance test.
- **Lean Startup:** your minimum product is a quad with no Jetson hovering in a net. Ask "why" five times on each crash log, and on 31 December choose to change course or continue.
- **Maker practice** (Dallas Makerspace, UMD drone lab): a shared charger with heat cutoff, a safety class, a quick guide. Charge at 1C or less (1.3 A for this pack) in a fire-resistant box. Store packs at 3.7 to 3.8 V per cell after 14 idle days.
- **University drone club** (Boston University UAV team): new members build in groups of 3 to 4 through fixed stages, from design to flight. Bring a classmate as spotter.

#### What this means for our project

**Plan.** Simulation track: your own model, then the same model through ArduPilot SITL. Hardware track: a Betaflight quad close to Agilicious, payload in place of the Jetson. Move to ArduPilot for autonomy, since its 6DoF frame suits version 2.

| Part | Choice | Price found | Where |
|---|---|---|---|
| Frame | Armattan Chameleon OG 6" (about 125 g) | USD 94.50 | flyfive33 |
| Motors ×4 | T-Hobby Velox V3 2306 1950 kV (rpm per volt), 6S | CAD 21.99 each (about USD 63 total, estimate) | Rotor Village |
| Flight controller + speed controller | SpeedyBee F405 V4 55A stack, or used GEPRC Taker 65A | USD 86.49 (sold out) / AED 380 | RaceDayQuads / dubizzle |
| Batteries ×3 | Tattu R-Line 6S 1300 mAh 120C | AED 209 each before VAT | RC Corner |
| Radio | Radiomaster Pocket ELRS (a long-range radio link) | AED 750 | Besomi |
| Props, receiver, charger, LiPo bag, smoke stopper, iron, multimeter | various | not found (estimate USD 150 to 220) | ask the lab first |

Estimated total: USD 780 to 850 (AED 2,900 to 3,100), less if the lab lends tools, a charger and a radio.

| Date (2026) | Work |
|---|---|
| Thu 10 Dec | Agilicious access form. Ask the lab about break access, a net, a thrust stand, LiPo storage. Install Ubuntu 24.04. Start the design log |
| Fri 11 | Buy parts locally. Start 45 min a day on an FPV (first-person video) flying simulator. Rigid-body core with RK4 (a standard step-by-step solver) at 1 kHz |
| Sat 12 | Motor lag (τ = 39 ms: time to reach 63% of a new thrust), thrust map, drag. Check hover |
| Sun 13 | Allocation matrix. Rate, attitude and position controllers |
| Mon 14 | Door mockup. Check 0 to 100 km/h in about 1 s against the paper |
| Tue 15 | Fly a path from the mapping team in your sim. Log time to target |
| Wed 16 | Add 40 ms delay and noise. Find the speed where path error passes the safety margin |
| Thu 17 | ArduPilot SITL flies its stock quad on waypoints |
| Fri 18 | Connect SITL to your model over JSON. **Simulated mission done** |
| Sat 19 to Sun 20 | Buffer. Write the verification matrix |
| Mon 21 | Thrust-test one motor: thrust, current, τ. Update the sim |
| Tue 22 | Build the frame and motors. Solder. Multimeter check |
| Wed 23 | Smoke stopper, then Betaflight: DShot (the digital motor signal), motor order and direction, receiver, failsafe |
| Thu 24 | Angle mode (self-levelling), blackbox (on-board flight log), hover in the net under 1 m. **Hover done** |
| Fri 25 | 5 to 8 short flights. Repairs |
| Sat 26 to Sun 27 | Sim study of canted rotors and jets. Time a 90° corner |
| Mon 28 | Hover with a 150 g dummy payload. Record hover throttle |
| Tue 29 | Fit the sim to the blackbox log |
| Wed 30 | Design review with a professor. Spare day |
| Thu 31 | Write-up. Decide next steps |

#### Your call

- **4S or 6S.** 4S matches Agilicious, so its numbers carry over. 6S has more power per gram, and the packs are in stock locally.
- **Chameleon 6" or a plain 5" frame.** The 6" leaves room for a computer later. The 5" is lighter, cheaper and clears doors more easily.
- **ArduPilot, PX4 or Agilicious for autonomy.** ArduPilot supports 6-DoF vehicles. PX4 has the clearest WSL2 docs. Agilicious has the best agile results but is gated and runs on ROS 1.
- **Your own sim.** It costs about three days and must be checked against real data. In return you understand all of it, and it handles jets.
- **New or used parts.** Used is cheaper and nearby; its history is unknown.
- **Borrow or build a thrust stand.** Hobby load-cell boards (HX711) read at most 80 times a second, which is too slow to catch a 39 ms motor response. A homemade stand gives static thrust only. Get τ from motor-speed logs or a lab stand.

#### Open questions

- Will Zurich give an undergraduate access, and how fast?
- Does the ADU lab have a net, a thrust stand and break access?
- Do indoor flights on campus fall under GCAA rules or only university rules?
- Thrust of the 6S motor with a 5.1-inch three-blade prop: no number found, so measure it.
- Amazon.ae and noon prices: not checked, because my search budget ran out.
- How fast does a gas-jet valve open, compared with the motor's 39 ms?

#### Sources

- Agilicious paper: https://arxiv.org/abs/2307.06100
- Agilicious repo: https://github.com/uzh-rpg/agilicious
- Flightmare repo: https://github.com/uzh-rpg/flightmare
- Aerial Gym: https://github.com/ntnu-arl/aerial_gym_simulator ; https://ntnu-arl.github.io/aerial_gym_simulator/3_robots_and_controllers/
- Isaac Gym and RTX 5080: https://forums.developer.nvidia.com/t/isaac-gym-preview-4-incompatible-with-rtx-5080-blackwell-sm-120-libphysxgpu-64-so-missing-sm-120-kernels/367941/2
- Isaac Sim requirements: https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html
- Isaac Sim in WSL2: https://forums.developer.nvidia.com/t/is-it-possible-to-run-isaac-sim-in-wsl2/349609
- PX4 WSL2: https://docs.px4.io/main/en/dev_setup/dev_env_windows_wsl.html
- ArduPilot JSON SITL: https://github.com/ArduPilot/ardupilot/blob/master/libraries/SITL/examples/JSON/readme.md
- ArduPilot 6DoF scripts: https://github.com/ArduPilot/ardupilot/tree/master/libraries/AP_Scripting/examples
- Colosseum: https://github.com/CodexLabsLLC/Colosseum
- AgIRoM build guide: https://jt7347.github.io/agirom-build-guide
- Oscar Liang build guide: https://oscarliang.com/how-to-build-fpv-drone/
- Georgia Tech build guide: https://hparch.gatech.edu/papers/drone_build_guide.pdf
- BU UAV First Build: https://sites.bu.edu/uav/first-build
- Formula SAE capstone (ASEE): https://peer.asee.org/35227.pdf
- Imperial Formula Racing: https://www.rs-online.com/designspark/imperial-formula-racing-2026
- NASA SE Handbook: https://www.nasa.gov/sites/default/files/atoms/files/nasa_systems_engineering_handbook_0.pdf
- Lean Startup: https://theleanstartup.com/principles
- UMD drone lab batteries: https://facilities.robotics.umd.edu/droneLab/safety/batteries.html
- Dallas Makerspace LiPo: https://talk.dallasmakerspace.org/t/lipo-chargers-or-how-not-to-burn-down-the-makerspace/5643?page=2
- Gulf News drone rules: https://gulfnews.com/living-in-uae/safety-security/uae-lifts-drone-ban-heres-how-to-get-your-drone-licence-and-fly-legally-1.500013879
- AliExpress times: https://winninghunter.com/blog/how-long-does-aliexpress-take-to-ship
- Prices: https://flyfive33.com/products/chameleon-og-6-frame-kit-choose-orange-or-silver ; https://rotorvillage.ca/t-motor-velox-v3-2306-1750-1950-2550kv-motor/ ; https://www.racedayquads.com/products/speedybee-f405-v4-bls-3-6s-30x30-stack-combo-f405-fc-8bit-55a-4in1-esc ; https://www.rccorner.ae/tattu-r-line-version-3-0-1300mah-22-2v-120c-6s1p ; https://besomi.com/ae_en/zop-power-222v-1300mah-120c-li-po-battery.html ; https://dubai.dubizzle.com/classified/toys/electronic-remote-control-toys/2026/5/21/geprf-taker-f405-bls-65a-v2-stack-2-087---194e598144c447969f214536bb84c3a5/

### 21.14 Measuring it

#### Summary

Standards bodies test small robots on cheap, repeatable props (buckets, cardboard, pool noodles), score completeness before speed, and demand repeated runs. NIST's usual target is 80% reliability with 80% confidence; I checked with the binomial distribution that this means 10 clean runs, or 20 with at most 1 failure, or 30 with at most 3. Racing benchmarks time laps very well but barely measure precision: the best-known time-optimal flight beat human pilots while missing its planned path by about 0.7 m RMS, enough to hit our 80 cm door. Below is a 7-module cardboard course with sizes, pass marks, a run-count plan, and a low-cost way to measure it.

#### Findings

**Standards and rule books**

- **NIST sUAS open lane.** Lane width S is 3, 6 or 9 m; length is 10S. Each test has 20 targets (20 cm buckets with a green ring, "aligned" only if the whole ring is visible) and a 5 or 10 minute limit. Any touch of a prop, the ground or the net, or leaving the lane, voids the whole trial. Metrics in order: completeness, points, reliability (points ÷ attempts), efficiency (points per minute). The score is the average of the last 5 trials after training until scores stop rising. Pass marks are a share of an expert's score (40, 60 or 80% as examples).
- **NIST payload test.** 5 drops scored 20/16/12/8/4 points within 4/8/12/16/20 ft of centre. Forms log lighting (lit means 300+ lux), wind, and one photo per scored item.
- **NIST ground robots.** Trials run 10, 20 or 30 repetitions "depending on the number of failures", aiming at 80% reliability with 80% confidence. My check: 10 runs allow 0 failures, 20 allow 1, 30 allow 3; each time a robot that is really only 80% reliable passes at most 20% of the time.
- **RoboCup Rescue 2026.** Doorways are robot width + 10 cm. Up to 10 traverses fit in 10 minutes. An autonomy award needs 6 successes out of 30. A proctor from another team scores each run.
- **DARPA SubT Finals.** A report earns 1 point if the object type is right and within 5 m. The last report's time breaks ties. Virtual entries run m scenarios with n repeats each, scored as the average of scenario averages.

**Racing benchmarks**

| Benchmark | Course | Result | Gap |
|---|---|---|---|
| Time-optimal flight (Foehn 2021) | 7 gates, 25×30×8 m, 36-camera Vicon | Mean lap 6.12 s, SD 0.028 s; best human 6.39 s, SD 0.26 s | Path error 0.7 m RMS |
| Swift (Nature 2023) | 7 gates, 75 m lap with Split-S | Won 15 of 25 races | My 95% interval: 39% to 79% |
| A2RL 2025 (MonoRace) | 11 gates of 1.5 m, 76×18×5.4 m, one camera + IMU, no track measuring allowed | 28.23 m/s top speed; winner flew 5 of 7 clean | My 95% interval: 29% to 96%; IMU clipped at 16 g |
| AlphaPilot 2019 | 5 gates, 74 m, gates known only to ±3 m | 11.36 s; 100% success at 5 m/s, 60% at 8 m/s | 3 attempts only |

A Split-S is a half-loop: through an upper gate, then back through a gate below it the opposite way. Foehn's group timed laps between 40 points around each lap, so the start line does not bias the time.

**Low-cost measurement**

| Method | Accuracy found | Limit |
|---|---|---|
| Commercial light gates (photocells) | 0.4 ms (maker's figure) | Time only, at fixed planes |
| Phone app, 30 fps, vs light gates | Bias 6 to 12 ms, worst 0.09 s | Frame rate sets the error |
| Phone, 240 fps (my calculation) | 4.2 ms per frame: 4.2 cm of travel at 10 m/s, 13.8 cm at 33 m/s | Needs fixed views |
| SteamVR Lighthouse v2 tracker | Mean 2 to 4 cm, flight outliers 5 cm | About 30 Hz; tested at 0.25 to 0.5 m/s |
| UWB radio (DWM1000) | About 10 cm RMS clear; up to 0.9 m with obstacles | Tested at 0.45 m/s |
| ArUco markers (15 cm, 1080p) | 3 to 5 cm at 1.3 m; 31 to 45 cm with one marker at 3 m; 4 to 5 cm with 5+ markers | 2 to 4 cm fixed bias |
| Total station survey | 1.1 mm alignment error | Static only |

Odd details: Lighthouse jitter is under 1 mm while its error is centimetres, so steady numbers are not correct numbers. UWB errors from fixed obstacles repeat every lap, so runs look consistent while all being off. Lighthouse and camera motion capture both use infrared and blind each other unless LED markers are used.

#### Cross-field ideas

1. **Car handling tests (ISO 3888-2).** Lane widths are formulas of car width $w$: $1.1w + 0.25$ m, $w + 1$ m, $1.3w + 0.25$ m. Our door widths should be formulas of vehicle width too, so a smaller vehicle faces an equally hard course.
2. **Crash-avoidance protocols (Euro NCAP AEB v4.3).** A run counts only if speed and side position (±0.05 m) stay in a window from start time T0. Logging is at least 100 Hz with 3 cm position accuracy. Runs are spaced 90 s to 10 min apart to keep brakes at one temperature. Speed rises 10 km/h after a clean stop and drops 5 km/h after a hit. We borrow the "invalid run" category (re-flown, not failed), fixed rest times for motors, and the speed ladder.
3. **Sports science (Hopkins 2000).** The typical error is the SD of the difference between two trials divided by $\sqrt{2}$. Practice trials remove learning effects, and a change is likely real once it passes 1.5 to 2 typical errors. The sprint-app study shows the camera frame rate, not the athlete, set the 30 fps error.
4. **Formula 1 telemetry.** Engineers plot each channel against position around the lap, with a delta-time line against a teammate, earlier laps or a simulation (Jalopnik); Mercedes logs over 250 sensors, about 30 MB per lap. The FastF1 library warns of ±10 m error when laps are lined up by added-up distance, so we line up runs by projecting position onto the planned path.
5. **Statistics practice (NIST e-Handbook).** The textbook interval for a success rate can fall below zero with few runs; NIST points to the Wilson interval, or the exact binomial interval when failures are rare.

#### What this means for our project

**Course** for a net of about 12 × 6 × 3 m (a guess; the lab size is not known). Vehicle width $w$ is taken as 0.4 m. Walls are 2.4 m cardboard panels on wooden feet. Tissue strips 10 cm long hang from every door edge so touches show on video.

| # | Module | Size | Measures |
|---|---|---|---|
| 1 | Sprint and brake | 6 m straight into a 1 m brake box | Peak speed, overshoot |
| 2 | Doorway | 2.0 m high; widths A = 1.2 m, B = 0.8 m, C = $w + 0.2$ m | Side error at door plane, touches |
| 3 | 90° corner | 1.2 m corridor, two 3 m legs | Entry speed, overshoot, time |
| 4 | Diagonal up-and-left | Two 0.6 m square windows; second 1.5 m ahead, 1.0 m left, 1.0 m up | Distance from the straight diagonal |
| 5 | Staircase | Tunnel 0.9 m wide, 1.0 m above 8 steps, rising 1.5 m over 2.2 m (34°) | Touches, time |
| 6 | Hidden wall | One of 3 panels moved 30 cm into the path in half the runs; map not updated | Detected, distance at detection, collision |
| 7 | Payload drop | 2.4 m room; rings of radius 10 to 50 cm scored 20/16/12/8/4 (NIST, scaled); 150 g bean bag | First-contact distance from centre |

Door clearance per side is

$$c = \frac{D - w}{2} = \frac{0.8 - 0.4}{2} = 0.20\ \text{m},$$

so 95% clean passes need a side-error SD near 10 cm, and 99.7% need 6.7 cm. Stopping distance $d = v^2/(2a)$ is 1.0 m from 10 m/s at 5 g but 11 m from 33 m/s, so full speed belongs outdoors.

**Pass marks** (first proposal, to tune in simulation):

| Metric | Pass |
|---|---|
| Mission success: all modules, no touch, bag within 50 cm | 80%/80%: 10 of 10, 19 of 20 or 27 of 30 |
| Door B side error, 95th percentile | ≤ 10 cm |
| Corner overshoot | ≤ 15 cm |
| Diagonal error, RMS / max | ≤ 5 / 10 cm |
| Hidden wall, no collision | ≥ 9 of 10 shifted runs |
| Payload mean score, bag intact | ≥ 12 (within 30 cm) |
| Real time ÷ simulated time-optimal time | ≤ 1.3 |

**Statistics plan.**

- The first 5 runs on a new layout are practice and unscored (Hopkins; NIST "last 5").
- With zero failures allowed, $n = \lceil \ln(1-C)/\ln R \rceil$ for reliability $R$ at confidence $C$: 8 runs for 80%/80%, 22 for 90%/90%, 45 for 95%/90%. Report the exact interval: 30 of 30 gives a 95% lower bound of 88.4%, 10 of 10 only 69.2%.
- For measured values, take SD $s$ from practice runs and pick $n$ so $t\,s/\sqrt{n} \le E$. With $s$ = 3 cm, ±1.5 cm needs 18 runs.
- To compare two designs, $n \approx 2(z_{\alpha/2}+z_\beta)^2(s/d)^2$ each: 16 runs to find a 1 SD difference at 80% power. Fly them in ABBA order to cancel battery and learning drift.
- Paper headline numbers: 30 valid runs per configuration.

**Measuring and logging.** Survey the course with a laser distance meter or borrowed total station; re-measure the hidden wall after each move. Put light gates at each module's entry and exit (cheap infrared break-beam pairs have no published accuracy, so check them against video), 240 fps phones along the door plane and above the target, and a Lighthouse tracker for full-path runs at 5 m/s or less. Onboard, log the IMU at 1 kHz with range above 16 g, the state estimate at 100 Hz or more, and motor commands. Flash one LED seen by every camera and logged onboard at start and end to fix clock offset and drift, as the Lighthouse study did. Each run record holds date, layout, door level, lux, battery voltage, software version, scorer, valid or invalid, and failure cause. Plot box plots of times and F1-style overlays against path distance, with delta to the best run and to the sim. Publish logs and code.

**Outdoors at 33 m/s,** two light gates 20 m apart give a 0.61 s crossing, so 240 fps backup video keeps speed error under 0.7%.

#### Your call

1. **Ground truth.** Light gates and phones are cheap but measure only at checkpoints. Lighthouse adds whole paths at about a tenth of motion-capture cost, but at 30 Hz it samples every 33 cm at 10 m/s and is proven only at slow speed. Suggestion: start with gates and phones, add Lighthouse for slow runs.
2. **Reliability target.** 80%/80% needs 10 clean runs; 90%/90% needs 22. The higher bar convinces more but costs batteries, time and broken props.
3. **Door widths.** Only the real 0.8 m door is simpler; a ladder scaled to $w$ shows where precision breaks.
4. **Touch rule.** NIST ends the run; RoboCup adds a 10 s penalty. Suggestion: end it, since a touch at 10 m/s is a crash in a real building.
5. **Blinding the hidden wall.** A helper picks the moved panel by lot so no one tunes code to it; this costs one extra person per session.
6. **Speed.** Fixed speed gives clean statistics; a Euro NCAP-style ladder (up 1 m/s after a clean run, down after a touch) finds top speed sooner but mixes conditions.

#### Open questions

- Net size, ceiling height, and whether props may be fixed down.
- No low-cost tracker has published indoor accuracy above about 5 m/s; we must check phones against Lighthouse ourselves.
- Whether 30 cm matches the real radio-map error.
- A payload dummy that behaves like a real 100 to 200 g package.
- An outdoor site and permit for the 33 m/s speed trap.

#### Sources

- NIST, sUAS Test Methods: Introduction (2020B1). https://nist.gov/system/files/documents/2020/07/06/NIST%20sUAS%20Test%20Methods%20-%20Introduction%20(2020B1).pdf
- NIST, sUAS Open Test Lane Forms Book. https://www.nist.gov/system/files/documents/2021/02/12/NIST%20sUAS%20Open%20Test%20Lane%20-%20Forms%20Book.pdf
- NIST, Response Robots: Ground Robot Tests. https://nist.gov/el/intelligent-systems-division-73500/standard-test-methods-response-robots/ground-robot-tests
- DARPA, SubT Challenge Finals Rules. https://www.darpa.mil/sites/default/files/SubT_Challenge_Finals_Rules.pdf
- RoboCupRescue Rules 2026D. https://rrl.robocup.org/wp-content/uploads/2026/06/RoboCupRescue-Rules-2026D.pdf
- Foehn et al., Time-Optimal Planning for Quadrotor Waypoint Flight (2021). https://arxiv.org/abs/2108.04537
- Kaufmann et al., Champion-level drone racing using deep reinforcement learning (2023). https://pmc.ncbi.nlm.nih.gov/articles/10468397
- Bahnam et al., MonoRace (2026). https://arxiv.org/abs/2601.15222
- Foehn et al., AlphaPilot: Autonomous Drone Racing (2021). https://arxiv.org/abs/2005.12813
- Hinderer et al., ArUco Marker Placement for Planar Indoor Localization (2025). https://arxiv.org/abs/2509.17345
- Taffanel et al., Lighthouse Positioning System (2021). https://arxiv.org/abs/2104.11523
- Zhao et al., UTIL UWB TDOA Dataset. https://arxiv.org/abs/2203.14471
- Euro NCAP, AEB Car-to-Car Test Protocol v4.3. https://cdn.euroncap.com/media/79864/euro-ncap-aeb-c2c-test-protocol-v43.pdf
- ISO 3888-2:2011 preview. https://cdn.standards.iteh.ai/samples/57253/5e8cdcc7c2fe4c0c8fe6f1de8beb5dba/ISO-3888-2-2011.pdf
- Hopkins, Measures of Reliability in Sports Medicine and Science (2000). https://statistics.sportsci.org/resource/stats/Hopkins_SportsMed_rely_00.pdf
- Marco-Contreras et al., Photo Finish app sprint timing (2024). https://pmc.ncbi.nlm.nih.gov/articles/PMC11511534
- NIST/SEMATECH e-Handbook 7.2.4.1. https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- Mercedes-AMG F1, Data and Electronics in F1 Explained. https://www.mercedesamgf1.com/news/feature-data-and-electronics-in-f1-explained
- Jalopnik, Formula One Telemetry: Explained. https://jalopnik.com/formula-one-telemetry-explained-1845819678/
- FastF1 documentation. https://docs.fastf1.dev/core.html

## 22. Analyses, figures and the trial-and-error loop

This section is a guide for Abdulrahman to do the work himself. It lists what top labs (MIT, ETH Zurich, University of Zurich, HKU) actually produce at each step, the figure that shows it, and the established tool that makes it. Claude can check the figures and the reasoning; making them is the learning.

### 22.1 The loop they run

Every strong result in the papers in section 19 came from the same loop, repeated many times:

1. **Predict before you test.** Write down, in the notebook, the number you expect and why (from a formula or a simulation).
2. **Test one thing.** Change one setting only.
3. **Put prediction and measurement in one figure.** Same axes, two lines or two sets of points.
4. **Explain the gap.** A gap is the most useful thing a test can give you. Faessler and others found that ignoring rotor drag made tracking error twice as large; they saw it as a gap between model and flight, then fixed the model (21.7, section 8.8).
5. **Fix the model or the design, then repeat.**

A failed test with a clear figure is progress. A passed test with no prediction teaches nothing.

**Notebook entry format** (one per test, dated, kept in git with the figures):

| Field | Example |
|---|---|
| Date and ID | 2026-12-11, E1-03 |
| Question | At what frequency does the metal target behind 20 cm concrete fade below noise? |
| Prediction and why | About 4 GHz, from the loss table in 5.2 |
| Setup | gprMax 2D, 2 mm cells, wall ε = 5.24, σ from ITU formula, Ricker pulse 1 to 5 GHz |
| Result | Figure E1-03.png |
| Gap | Target visible up to 3.5 GHz; prediction too optimistic by 0.5 GHz |
| Why | Did not count reflection losses at both wall faces |
| Next change | Add surface losses to the prediction; rerun at 3.5 to 4.5 GHz in 0.1 GHz steps |

### 22.2 Tools (each used for its own job)

| Job | Tool | Notes |
|---|---|---|
| Numbers, models, small simulations | Python with NumPy, SciPy, pandas | Everything else builds on these |
| Paper-quality 2D figures | Matplotlib | Export as vector PDF or SVG; one style file for every figure |
| Interactive exploring | Plotly | For looking around a result before making the final figure |
| 3D building maps, voxel grids | PyVista | Show true walls, rebuilt walls, ghosts and misses in different colours |
| Point clouds (lidar, radar points) | Open3D | |
| Radar wave fields from gprMax | gprMax's own plotting tools, then Matplotlib; ParaView for its 3D geometry files | |
| Flight logs (ArduPilot, PX4) | PlotJuggler (drag-and-drop time plots of any logged signal), UAV Log Viewer, PX4 Flight Review | |
| Flight logs (Betaflight) | Betaflight Blackbox Explorer (now inside the Betaflight app), PIDtoolbox | Built-in spectrum view for vibration and filter tuning |
| Robot data over time (map, path, vehicle, sensors together) | Rerun or Foxglove | Replays a whole mission in 3D |
| Optimisation (trajectories, design search) | SciPy optimize, CasADi (nonlinear optimal control), CVXPY (convex problems such as force-envelope margins) | |
| Airflow | AirShaper, or OpenFOAM with ParaView | Section 8.14, stage S2 |
| Statistics | SciPy stats (binomial confidence intervals, as in 21.14) | |

### 22.3 The figures, part by part

Each line: the figure, what it shows, and what a good result looks like.

**Mapping (Part A)**
- **A-scan and B-scan from gprMax.** Signal against time at one antenna position (A-scan), and many positions side by side (B-scan). The wall shows as a strong line, the target as a hyperbola-shaped curve. Good: the target's hyperbola is clear, and its apex is shifted by the wall delay predicted in 5.3.
- **Loss against frequency for each material.** One line per material from the ITU formulas in 5.2, with gprMax points on top. Good: the points sit on the lines.
- **Point spread function.** The image of a single small target. Its width along each axis is the real resolution, to compare with $c/2B$ and $\lambda R / 2L$ (5.5).
- **Image slices with and without wall compensation.** Two panels side by side, the true wall outline drawn on both. Good: the compensated image sits on the outline, the other is shifted outward.
- **3D map against truth.** PyVista view, with correct walls in one colour, missed walls in another and ghost walls in a third.
- **Wall position error.** A histogram, or a cumulative curve showing what share of walls is within x cm.
- **Score against settings.** IoU against number of sides (E7, bar chart), against clock error (E8, line), against frequency.
- **Link budget waterfall.** A bar chart that starts at sent power and steps down through each loss and up through each gain to the received power, with the noise floor drawn across.

**People (Part B)**
- **Range against time map.** Distance on one axis, time on the other. A walking person draws a slanted track; a still person draws a line that wobbles slightly.
- **Breathing spectrum.** Spectrum of the phase at the person's range. Good: a clear peak near 0.25 Hz, and a smaller one near 1 to 1.5 Hz for the heartbeat if the signal is strong.
- **Micro-Doppler image.** Frequency against time. Legs and arms make a pattern a classifier can learn.

**Path (Part C)**
- **Path over the map, coloured by speed.**
- **Clearance along the path.** Distance to the nearest true wall against distance travelled, with the safety margin drawn as a line. Good: the curve never drops below the line.

**Drone (Part D and section 21)**
- **Thrust stand curves.** Thrust, current and grams per watt against throttle.
- **Motor step response.** Motor speed after a sudden throttle change, with the fitted time constant (from motor-speed logs, 21.13).
- **Force envelope.** 3D plot of every push the vehicle can make (21.1), and the "agility card" numbers as a table.
- **Design trade-off front from the size sweep (S1).** Each dot one design; axes such as indoor time against payload, coloured by sideways response time. The best designs form an edge; pick from that edge.
- **Airflow pictures (S2).** Pressure on the body and the propwash, from AirShaper or ParaView, next to the measured drag number.
- **Planned against flown path.** Both drawn in 3D, plus error against time and an error histogram. This is the figure almost every agile-flight paper shows.
- **Speed and acceleration profile.** Against distance along the path (the way F1 teams compare laps, 21.14), planned and flown on the same axes.
- **Vibration spectrum.** From the motion sensor in flight, showing frame resonance and motor noise (21.4). Good: no tall peaks inside the control range.
- **Controller frequency response (Bode plot).** How strongly and how late the vehicle answers commands of different speeds; shows how much safety margin the control loop has.
- **Battery in flight.** Voltage, current and temperature against time during a speed run (21.5). Good: voltage stays above the design value until the end.
- **Simulation against real.** The same manoeuvre in the simulator and in flight on one plot, and the difference between them (S6).
- **Monte Carlo results (D3).** Crash rate against map error size, one line per design (tilt only, canted rotors, gas jets).

**Testing (21.14)**
- **Success rate per course module, with 95% confidence intervals.** Good: the lower end of each interval is above the target.

### 22.4 What makes a figure look like it came from a top lab

- One message per figure; the caption says that message in one sentence.
- Units on every axis.
- Prediction and measurement, or new method and baseline, on the same axes.
- Error bars or confidence intervals, and the number of runs.
- Failures shown, not hidden.
- Colour-blind-safe colours, the same colour for the same thing in every figure.
- Vector export (PDF or SVG), the same font and sizes throughout, from one Matplotlib style file.
- The script that made each figure kept next to it, so it can be rebuilt from the raw data.

### 22.5 Where to look at real examples

Open the figures in these papers and copy their habits, not their pictures:

- Agilicious and Swift (section 19): planned against flown paths, speed profiles, simulation against real.
- Foehn and others, time-optimal planning: speed profiles along a track compared with human pilots.
- Faessler and others, rotor drag: tracking error with and without a model term.
- SUPER: success rates over many trials, speed against clutter.
- Cranfield, DRDC and Army Research Lab radar papers: point spread functions, image slices of buildings, before and after wall compensation.
- Wilson and Patwari, radio tomography: image against true position, error against number of links.

### 22.6 More methods top labs use

**Checking the tools before trusting them**
- **Verification.** Run cases with a known textbook answer first: the wall reflection from 5.3 in gprMax, free-space loss in Sionna, a falling body in your drone simulator. If these are wrong, nothing after them counts.
- **Grid-size check.** Halve the cell size in gprMax (and the mesh in CFD). If the answer changes, the cells were too big.
- **Validation.** Compare simulation against a real measurement, even a small one, before relying on the simulation.

**Designing experiments**
- **Design of experiments.** Change several settings in a planned pattern (factorial or Latin hypercube) instead of one at a time, when there are many settings. gprMax has a built-in Taguchi optimisation option for this.
- **Sensitivity analysis.** Find which input moves the result most (a "tornado" bar chart, or Sobol indices). That tells you what to measure carefully and what to ignore.
- **Uncertainty propagation.** Run the same case many times with wall materials, thicknesses and positions drawn at random within their real ranges. Report the spread, not one number.
- **Ablation.** Switch off one part (wall compensation, shadow mode, people-as-door evidence) and measure how much the score drops. Papers use this to prove each part earns its place.
- **Baselines.** Always compare against a known method: plain back-projection, Wilson and Patwari's tomography, a plain quadrotor. A new method only means something next to a baseline.
- **Surrogate models and Bayesian optimisation.** When each simulation is slow, fit a cheap model to a few runs and let it choose the next run. Used for the design search in S1.

**More analyses and figures**
- **Radar:** sidelobe levels of the point spread function; detection probability against false-alarm rate for people (a ROC curve); automatic detection thresholds that adapt to the noise around each point (CFAR).
- **Maps:** precision and recall for walls; average and worst distance between rebuilt and true walls (Chamfer and Hausdorff distances).
- **People:** a confusion matrix for person, animal and nothing.
- **Planning:** computation time per replan, as a histogram; success rate against time allowed for planning.
- **Motion sensor noise:** the Allan deviation plot, the standard way to describe an IMU's noise and drift.
- **Antennas:** radiation pattern, simulated with openEMS (free) and measured by turning the antenna in front of a fixed SDR.
- **Frame:** natural frequencies from a tap test (tap the arm, record with the motion sensor, look at the spectrum), checked against a finite-element model (FreeCAD FEM or CalculiX).
- **Heat:** thermal camera pictures of motors, ESC and battery after each speed run.
- **Electrical noise:** check whether the motor controllers disturb the motion sensor and radios, using the SDR as a spectrum analyser.
- **Latency:** measure the real delay from an event to the motors reacting, for example with an LED and a high-speed phone video in the same frame.
- **Noise level:** how loud the vehicle is near the person, in decibels.

**Calibration in the lab**
- **Camera and motion-sensor calibration** with Kalibr (ETH Zurich), before any vision-based flight.
- **Sensor time alignment:** check that every sensor's timestamps agree; small offsets ruin fusion at speed.
- **Truck antenna positions:** survey them to the centimetre before each scan.

**Reliability and failure**
- **FMEA (failure mode and effects analysis):** a table of every part, how it can fail, how bad that is, how likely, and how you detect it.
- **Fault tree:** start from "vehicle hits the person" and draw every chain of events that leads there.
- **Root cause after every crash:** ask "why" until you reach something you can change (the "5 whys"), and write it in the notebook.

**Making results repeatable**
- One git repository with code, settings files, notebook and figures; a tag for each experiment.
- Fixed random seeds, and the exact package versions saved (the environment file, or a Docker container).
- An experiment tracker (MLflow or Weights and Biases) to keep every run's settings and numbers.
- Automatic tests that rerun the verification cases on every code change (GitHub Actions).
- A "digital twin": one scene description of building, trucks and vehicle that every simulator reads, so they never disagree.

**Writing and sharing**
- A related-work table: every paper in section 19 as a row, what it can and cannot do as columns, so the gap is visible at a glance.
- A supplementary video for every flight result, including slow motion from a high-speed phone camera.
- Release the dataset and code where the dual-use review in 21.12 allows it.
- Ask a professor to review before submitting; pick a venue (for example IEEE Robotics and Automation Letters, IROS or ICRA) and check its current deadline.

### 22.7 Even more methods

**Keeping a big project from falling apart (systems engineering, as NASA and MIT capstone teams do it)**
- **Concept of operations.** A one-page story of a full mission, second by second: who presses what, what each truck and computer does, what the vehicle does. Every design choice should fit this story.
- **Requirements table with traceability.** Each requirement gets an ID, a number and the test that proves it (for example "R-07: reach a person 30 m inside within 10 s, proved by test D-12"). Every test points back to a requirement, so nothing is built that nobody needs and nothing needed goes untested.
- **Budgets with margins.** Keep running tables for mass, power, time (the 10 s mission) and error. The **error budget** is the most important one here: map error, truck tracking error and path-following error all have to fit inside the gap between the vehicle and the door frame. If the errors are independent they add as $\sigma_{total}=\sqrt{\sigma_1^2+\sigma_2^2+\sigma_3^2}$; in the worst case they add straight. Draw it as one stacked bar against the gap.
- **Interface control document.** For every link between parts (map to planner, planner to vehicle, truck tracker to vehicle), write what data moves, its units, its coordinate frame, how often and how late. NASA lost the Mars Climate Orbiter in 1999 because one team used pound-force seconds and the other newton seconds.
- **Weighted decision matrix (Pugh matrix).** List the criteria, give each a weight, score each design against a reference design. Use it for the v2 choice (canted hexarotor, CO2 jets, tilted rotors) after D3.
- **Design reviews.** NASA runs a concept review, a preliminary design review and a critical design review before building. Before each stage, present the design to someone whose job is to find holes (a professor, a club member).
- **Readiness level per part.** NASA's technology readiness levels (1 is "idea on paper", 9 is "proven in real missions"). Mark each part of Clew so you can see which part is holding the rest back.

**Finding dangers before they happen**
- **STPA (System-Theoretic Process Analysis).** Developed at MIT by Nancy Leveson. FMEA (22.6) looks at parts breaking; STPA looks at commands that are wrong even when nothing is broken, for example "go" sent while the map is out of date, or "brake" sent too late. The handbook is free.
- **Safety case.** A written argument for each test: the claim ("this flight is safe enough"), the reasons, and the evidence for each reason (test results, checks). Goal Structuring Notation is the standard way to draw it.
- **Pre-mortem** (Gary Klein). Before a big test, imagine it already failed, and everyone writes down why. Fix the top reasons first.
- **Flight test cards.** One card per flight: the goal, the steps, the limits, the abort rules and who does what. Flight test pilots work this way.
- **Build-up approach.** Raise speed (or any risky setting) in small steps, and take the next step only when the last one matched the prediction.
- **Go/no-go list** before every flight: battery voltage, props, failsafe, kill switch, area clear, wind.

**Measuring the vehicle on the bench**
- **Centre of mass.** Hang the vehicle from one point, draw the vertical line, repeat from a second point. The centre of mass is where the lines cross.
- **Moment of inertia** (how hard it is to start it spinning) with a **bifilar pendulum**: hang it from two strings $d$ apart and $L$ long, twist it slightly, time one swing $T$. Then $I=\dfrac{m g d^2 T^2}{16\pi^2 L}$. Repeat for each axis. Your simulator needs these numbers.
- **Motor and propeller constants.** Fit thrust $F=k_T\omega^2$ and torque $Q=k_Q\omega^2$ from the thrust stand, where $\omega$ is motor speed.
- **Propeller balancing.** An unbalanced propeller shakes the frame and the motion sensor. A cheap magnetic balancer fixes it.
- **Battery internal resistance.** Measure the voltage drop under a known current step: $R=\Delta V/\Delta I$. Rising resistance means the battery is wearing out; check it before every speed run.
- **Drag without a wind tunnel.** Fly at a steady speed and log the tilt angle $\theta$. Then $T\sin\theta=D$ and $T\cos\theta=mg$, so $D=mg\tan\theta$. This lumps rotor drag in with body drag, so compare it with the AirShaper number from S2.
- **Antenna match** with a NanoVNA (a cheap handheld network analyser). It measures how much power bounces back from the antenna instead of going out. Below about $-10$ dB at the working frequency is usually acceptable.

**Learning the real vehicle from flight data (system identification)**
- **Chirp test.** ArduPilot's System ID flight mode feeds a "chirp" (a wiggle that sweeps from slow to fast) into one axis and logs the response. From that log you get the Bode plot in 22.3 and fit your model's numbers.
- **Step and doublet tests.** A sharp command (step) or a sharp command and back (doublet). Read rise time, overshoot and settling time from the plot.
- **Residual models.** Swift fitted the difference between its simulator and real flights from real data, then trained with that difference included. Do the same at S6: fit what your model misses, add it back.

**Checking the vehicle's sense of where it is**
- **Trajectory error.** ATE (absolute trajectory error): after lining up the estimated path with the true path, the average distance between them. RPE (relative pose error): error over short pieces, which shows drift. The evo tool computes both and makes the standard plots.
- **Filter consistency (NEES).** A state estimator, such as a Kalman filter, reports its own uncertainty. NEES checks whether that matches real errors: with error $e$ and reported uncertainty $P$, $\epsilon=e^\top P^{-1}e$ should average about the number of values in $e$. If the filter claims ±5 cm while the real error is 20 cm, it is overconfident, and the planner will trust it too much.
- **Uncertainty ellipses** drawn along the flown path, growing and shrinking as truck fixes arrive.

**More for the map**
- **Corner reflector.** A three-sided metal corner that sends radar straight back to where it came from. It is a target of known strength: use it to calibrate the radar and to measure the real point spread function.
- **Clutter removal.** Subtract a scan of the empty scene, or split the data into patterns with SVD (singular value decomposition) and remove the strongest one, which is usually the front wall. Both are standard in through-wall radar papers.
- **Range-Doppler map.** Distance against speed in one picture; moving people stand out from still walls.
- **Real floor plans as test buildings.** CubiCasa5K (5,000 floor plans) and Structured3D (3,500 house designs) are public datasets. Turn plans into 3D scenes for gprMax and Sionna so your tests also cover buildings you did not draw yourself.
- **Room graph check.** Turn the map into rooms (dots) and doors (lines) and compare with the true graph. A wall 10 cm off is fine; a missing door is a failed mission.
- **F-score at a distance.** The share of the rebuilt surface within $x$ cm of the true surface, and the reverse, combined into one number. 3D reconstruction benchmarks such as Tanks and Temples use it.
- **The mission number.** Plan the path in the rebuilt map, then check it against the true map: does it cross a wall, and what is its smallest clearance? This is the one score that decides whether the map is good enough.

**Statistics**
- **Rule of three.** If $n$ runs in a row all succeed, the failure rate could still be as high as about $3/n$ (95% confidence). 20 clean runs only show the failure rate is under about 15%.
- **Bootstrap.** Resample your results many times to get a confidence interval for any number, such as the median wall error.
- **Paired comparisons.** Compare two designs on the same maps with the same random seeds. Differences between maps then cancel out, and you need far fewer runs.

**More optimisation tools**
- **pymoo** for multi-objective search (for example the NSGA-II method). It produces the design trade-off front in 22.3 directly.
- **Optuna** for tuning many settings automatically, such as planner weights or filter settings.
- **Design for the whole range.** Pick the design that works across the whole range of map errors, not the one that is best at a single value.

**More figures**
- **Error budget bar** against the door gap.
- **Energy flow (Sankey) diagram.** Battery energy splitting into motor losses, ESC losses, propeller losses and useful push. Matplotlib has a Sankey module.
- **Parallel coordinates** (Plotly). Each design is one line across several axes (mass, thrust-to-weight, time, payload); good for seeing patterns in a big sweep.
- **Safe operating region.** A heatmap of success rate over speed and map error. The edge of the green area is the limit of the system.
- **Mission timeline.** Scan, compute, plan, fly and deliver as bars against the 10 s budget, planned and measured.

**Research habits**
- **Reproduce one published result first.** For example, Wilson and Patwari's tomography figure in your own simulation. It proves your tools work and teaches you the method.
- **Citation chaining.** From one key paper, read what it cites (backward) and what cites it (forward), using Google Scholar's "Cited by", Semantic Scholar or Connected Papers.
- **Weekly figure review.** Show your newest figures to someone every week and ask what they would doubt.
- **Raw data is never edited.** Keep it read-only, process copies, and name files by date and test ID. When releasing data, write a short "datasheet" for it (Gebru and others): what was measured, how, and what it should not be used for.

**Testing the way responders test**
- **NIST standard test methods for response robots.** NIST, with ASTM and the NFPA, built fixed test courses for small drones (manoeuvring, payload, sensors) so results compare across teams. Model your course modules on them.
- **Ask the people who would use it.** Robin Murphy's work at Surfside showed responders wanted things designers had not expected. Through ADU, ask UAE Civil Defence or a police search and rescue team what they would need from Clew.
- **Disaster City** at Texas A&M is a real collapsed-building training site. It is a long-term goal, not a first step.

**Sources for 22.7**
- NIST, Standard Test Methods for Response Robots, aerial systems. https://www.nist.gov/el/intelligent-systems-division-73500/standard-test-methods-response-robots/aerial-systems/aerial
- Leveson and Thomas, STPA Handbook (MIT, 2018). https://psas.scripts.mit.edu/home/get_file.php?name=STPA_handbook.pdf
- ArduPilot, System ID mode. https://ardupilot.org/copter/docs/systemid-mode-operation.html
- Kalervo and others, CubiCasa5K (2019). https://arxiv.org/abs/1904.01920
- Zheng and others, Structured3D (2020). https://arxiv.org/abs/1908.00222
- Grupp, evo trajectory evaluation. https://github.com/MichaelGrupp/evo
- pymoo. https://pymoo.org
- Optuna. https://optuna.org
- Klein, Performing a Project Premortem (Harvard Business Review, 2007). https://hbr.org/2007/09/performing-a-project-premortem
- Gebru and others, Datasheets for Datasets (2018). https://arxiv.org/abs/1803.09010

### 22.8 Ideas from the Mazda and OpenAI "Astra" work

In late 2026 OpenAI and Mazda showed an AI system (Astra, inside Codex) designing car parts with Mazda's crash and aerodynamics engineers. Abdulrahman shared a one-minute summary video of it (by Dirk Molitor, from OpenAI's post of 8 December 2026). The numbers below are OpenAI's own claims, all from simulation. For Clew, the useful parts are how the work was run and how it was shown. Press reports also note a gap: Astra did not always respect factory limits, tolerances and assembly, and engineers had to check its designs. The same will be true of anything Clew's simulators suggest.

**How they thought (and the Clew version of each)**

| What they did | Clew version |
|---|---|
| Named the loop and showed it on every step: Design → Mesh → Simulate → Iterate | Mapping: Scene → Simulate radar → Rebuild map → Score → Change one thing. Vehicle: Design → Simulate → Fly → Fit model |
| Started from a plain baseline (a "rectangular blank" crash can, the "production panel") and gave every result as a change against it | Baselines: plain back-projection for the map, a plain quadrotor for the vehicle. Every headline is "X better than baseline" |
| Reported the gain together with what stayed the same: "nearly twice the energy absorbed, lighter, same peak force" | "Reaches the person 1.5 s sooner, same smallest clearance, same thrust-to-weight." A gain that breaks another limit is not a gain |
| Wrote "(in simulation)" next to every number | Mark every Clew number as simulation, bench or flight |
| Improved the front panel by 12.8% locally, then found whole-car drag went up, so moved to optimising the whole car | The biggest lesson for Clew. A sharper radar image may not give a safer path; a faster vehicle may crash more. Always finish with the mission number (22.7): time to the person, and whether the path works in the true building |
| Explored designs as a tree: original → three variants → refined versions of the best | Draw the same tree for vehicle shapes and for map methods, so you can see which branch each result came from |
| Checked mesh quality against written limits (edge size, aspect ratio, angles) before simulating | Write limits before each gprMax run: cell size at most $\lambda_{min}/10$ inside the densest material, time step from the solver, absorbing boundary thickness. Show them as a checklist next to the result |
| Searched with one solver (OpenFOAM) and checked the best design with a different one (STAR-CCM+) | Search in Sionna (fast), confirm the winners in gprMax (slow, different method). Two solvers agreeing is much stronger than one |
| Ran four agent teams in parallel (one lead and three explorers each) with a shared results board; teams reproduced each other's claims before using them, then combined the best parts (one team's spoiler with another's nose and wheels) for a 9.3% drag cut | When you run Claude agents on your PC, give each team one question, one shared results file, and a rule: reproduce a result before building on it. Then combine the best parts, for example one team's truck layout with another's wall compensation |
| Trained a fast "surrogate" model on a public set of 500 varied cars (DrivAerML) and showed its error falling as it saw more examples: 5.7% with none, 1.14% with 67, 0.95% with 400 | Train a fast model to predict map score from building layout and truck settings, using the floor-plan datasets in 22.7. Plot its error against the number of gprMax runs it learned from |
| Used the surrogate to try 1,200+ designs in 4 hours, then checked the best one with the slow solver | Same for truck positions, frequencies and vehicle sizing: search fast, confirm the top few slowly |

**How they showed it (figure types to copy)**

- **Best-so-far staircase.** Each trial is a dot, the best result so far is a step line, the baseline is a dashed line. One look shows how fast the search improved and when it stalled. Use it for every optimisation in S1 and E-experiments.
- **Trade-off front.** Energy absorbed against mass, with the best edge drawn and the chosen design marked. Clew: indoor time against payload, or map accuracy against scan time.
- **Two curves, one table.** Force against crush distance for the old and new part, with mass and energy in a small table below. Clew: motor speed step response for two motors, or thrust against airspeed for two propellers.
- **Before and after on the shape itself.** The original outline in grey, the new one in colour, a zoomed detail and the largest change in millimetres (44.4 mm on the bumper). Clew: true wall in grey, rebuilt wall in colour, with the largest wall error in centimetres.
- **Error painted on the 3D shape.** Pressure error coloured on the car surface next to a predicted-against-true scatter plot. Clew: colour every wall voxel by its position error, and the flown path by its clearance.
- **Teams over time.** One staircase line per team on the same axes. Clew: one line per design family (tilt-only, canted rotors, gas jets) in the D3 crash-rate study.

**How the story was laid out**

- Numbered chapters (01 to 06), each titled with what happened, not a slogan ("Crash can: designed, meshed and crashed").
- One big number per chapter, with one line saying what it means and under which conditions.
- The tools used in that chapter shown as small labels under it (Siemens NX, HyperMesh, OpenFOAM).
- The screen shows the work being done: the actual simulation and plots, as well as the final picture. This matches the rule in this plan that the process is an output too.
- A strip of thumbnails at the bottom shows where you are in the story.
- The source on every frame.
- Light figure panels with thin lines, grey for the baseline, one strong colour for the chosen design and one softer colour for all other trials, kept the same in every figure.

**A Clew results reel in the same shape** (your call on order and wording)

| Chapter | What it shows | Headline number | Tools |
|---|---|---|---|
| 01 The building and the trucks | The test scene from a real floor plan, the four trucks, the true walls | Building size, wall types | Sionna, PyVista |
| 02 Seeing through the wall | B-scan, then the image with and without wall compensation | Wall position error, cm | gprMax, Matplotlib |
| 03 The map against the truth | 3D map coloured by error, room graph check | Wall F-score, doors found | PyVista |
| 04 Finding people | Range-time map, breathing peak | Detection rate and false alarms | NumPy, Matplotlib |
| 05 The path | Path planned in the rebuilt map, checked in the true map | Smallest clearance, cm | Python planner, PyVista |
| 06 Choosing the vehicle | Best-so-far staircase and trade-off front from the size sweep | Time to the person, s | pymoo, Matplotlib |
| 07 The flight | Planned against flown path, speed along the path | Tracking error, cm; success rate | ArduPilot SITL, PlotJuggler, Rerun |

**Sources for 22.8**
- AI Magazine, OpenAI, Mazda and CGR: Inside the Physical Engineering AI Race (November 2026). https://aimagazine.com/news/openai-mazda-cgr-inside-the-physical-engineering-ai-race
- Quasa, OpenAI Puts Astra Into CAD, but Engineers Still Fix Manufacturing Gaps. https://quasa.io/stories/openai-puts-astra-into-cad-but-engineers-still-fix-manufacturing-gaps
- The video's own source line: openai.com, "How Mazda and OpenAI are redefining automotive design with Astra", 8 December 2026 (not opened directly).
