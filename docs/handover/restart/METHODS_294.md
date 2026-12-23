# 294 ways to find the walls

Written 23 December 2026. These are ideas. Only the lines marked "tried" were tested, all in simulation.

**Where the radar stands**
1. Antenna at 4.1 m for upstairs (tried: finds walls, too many false lines)
2. Antenna at 1.2 m, through the garden wall, for the ground floor
3. A separate antenna height for each floor
4. Scan at five heights and keep walls seen at all five
5. Slide the antenna up a pole to act as one tall antenna
6. Walk 30 m, past both ends of the house
7. Walk all the way round the house
8. Scan from the two sides as well
9. Face the house corner, so two walls show at once
10. Walk a curve, so each wall is hit from many angles
11. Walk toward the house while scanning
12. Repeat 5 m further back and drop lines that shift
13. Stand 10 m away where the street is narrow
14. Stop every 5 cm
15. Uneven gaps between stops, to break up repeating ghosts
16. Drone flying a flat grid in front of the house
17. Drone above the roof, looking down
18. Drone level with each floor slab
19. Two drones, one on each side
20. Drone looking in at window height
21. Scan through the open gate
22. Aim along the side of the house
23. Scan over rough or planted ground, for weaker ground bounces
24. Lay radio-absorbing foam on the ground outside
25. Tilt the antenna up, away from the ground
26. Mount the antenna on a car roof
27. Slide the antenna on a rail on a van
28. Two men in line, at two distances
29. Repeat the walk 20 times and average
30. Scan at night, when little moves

**Two units together**

31. One sends, the other listens behind the house
32. Map how much signal is lost along each straight line
33. Combine many crossing lines, like a hospital CT scan
34. Time the crossings, because concrete slows the wave
35. Fixed sender, listener walks round
36. Both walk the same way on opposite sides
37. Both walk in opposite directions
38. Sender and listener 5 m apart on the same side
39. Sender low, listener high
40. Sender high, listener low, then compare
41. Listener placed where side walls bounce the signal
42. Three listeners left around the plot
43. Sender left outside while the men move
44. Ring of eight cheap listeners
45. Compare one-way and two-way signals for wall thickness
46. Keep only walls both men see (tried: failed)
47. Each man draws only the half nearest him
48. Match one man's wall front to the other's wall back
49. Check that both men's distances add up to the house depth
50. Share one clock by cable
51. Share one clock by radio
52. Play the echo back reversed, so it focuses on the wall
53. Look for the shadows walls cast behind the house
54. Drone sends from above, man listens below
55. Two drones rising together, floor by floor
56. Swap roles and drop whatever changes
57. Use only spots where both beams cross
58. Panel with eight senders and eight listeners

**Which waves**

59. Low waves, 0.5 to 1.5 GHz (tried: first look failed on one house)
60. Very low waves, 100 to 400 MHz
61. One wide sweep, 0.5 to 6 GHz
62. Finer frequency steps, so far echoes can't wrap into the house
63. 6 to 8 GHz through windows
64. 24 GHz through glass and wooden doors
65. 60 GHz through open windows
66. Car radar, 77 GHz, through openings
67. Keep walls that show in two bands
68. Compare bands to tell concrete from gypsum
69. Upright waves only
70. Flat waves only
71. Listen for waves that come back turned
72. Use all wave directions, to tell walls from corners
73. Circular waves, which flip differently on double bounces
74. Short pulses
75. Smooth frequency sweeps
76. Random noise signals
77. Coded signals
78. Frequencies in random order
79. Listen longer at each stop
80. Skip frequencies used by nearby Wi-Fi
81. Pick the band this wall lets through best
82. Test the garden wall first, then choose the band
83. Use the angle where the front wall reflects least
84. Use frequencies where hollow blocks let more through
85. Measure how the echo's phase changes with frequency
86. MUSIC, a method for splitting close echoes
87. ESPRIT, another echo splitter
88. Matrix pencil, a third echo splitter
89. Extend the band by prediction
90. Mark where each echo starts instead of its peak
91. Change the sweep speed to expose wrapped echoes
92. Average many small bands to calm the speckle

**Removing false echoes**

93. Leave out the roof edge depth (tried: line gone, no extra house passed)
94. Subtract the calculated roof echo, keeping walls at that depth
95. Do the same for window tops
96. Remove the first, second and third garden wall copies
97. Drop echoes that move like ground bounces
98. Compare far-apart heights: walls stay put, ground bounces move
99. Antenna that is deaf toward the ground
100. Antenna that is deaf toward the roof edge
101. Model the front wall and subtract it
102. Remove whatever stays the same along the walk, to reveal cross walls
103. Listen only in chosen time slots
104. Remove the strongest shared pattern (SVD)
105. Split steady background from small details (robust PCA)
106. Separate mixed echoes by their statistics (ICA)
107. Remove the strongest echo, look again, repeat
108. Undo the ringing of the hollow blocks
109. Predict repeats and remove them, as oil surveys do
110. Predict multiple bounces from the data itself
111. Sort echoes by slope (Radon filter)
112. Sort echoes by direction and frequency
113. List every two-bounce path outside and delete matches
114. Laser-scan the outside, simulate it and subtract it
115. Scan an identical empty villa and compare
116. Remove echoes from shutters and window grilles
117. Remove anything that moves between scans
118. Scan parked cars separately and remove them
119. Drop lines longer than the house
120. Drop lines outside the house outline
121. Drop echoes that spread too wide
122. Drop echoes that focus better at another height
123. Drop echoes that focus better at another distance
124. Repeat with another frequency step to catch wraps
125. Favour spots where all stops agree in strength
126. Favour spots where all stops agree in phase
127. Capon focusing, which adapts to interference
128. Filters that suppress side echoes
129. Split the walk in two and compare the halves
130. Use the echo's sign: entering or leaving concrete

**Reading walls from the picture**

131. Our older line rule (tried: failed on three of three)
132. Our whole-wall reader (tried: passed one of three)
133. Allow "nothing here" unless a second sign agrees
134. Rule learned from examples (tried: failed)
135. Find the openings first (tried: failed)
136. Compare each line with random lines from the same scan
137. Vote for straight lines (Hough)
138. Fit lines while ignoring outliers (RANSAC)
139. Grow wall outlines until they fit
140. Allow only right-angled walls
141. Require walls to close into rooms
142. Require a minimum room size
143. Look for corridor-width gaps
144. Require each wall to join another
145. Check whether both floors share a wall
146. Use upstairs walls as hints for downstairs
147. Expect bathrooms stacked above each other
148. Look for both faces, 10 or 20 cm apart
149. Count rooms from the windows
150. Assume walls rarely meet the middle of a window
151. Start from the front door and entrance hall
152. Use air conditioner positions as hints
153. Simulate thousands of layouts and keep the best match
154. Keep many possible layouts, each with a probability
155. Let the search add and remove walls freely
156. Cut the picture into rooms (graph cut)
157. Solve all walls at once as a yes-or-no puzzle
158. Find the best path along each depth
159. Let neighbouring spots vote together
160. Rebuild the scan from as few walls as possible
161. Favour flat areas with sharp edges
162. Force both men and all heights to share walls
163. Fuse all scans in one data block
164. Fit the full wave to the full house
165. Use a faster, simplified version of that fit
166. Adjust the walls automatically until simulation matches scan
167. Train a network on 10,000 simulated villas
168. Let a layout-generating AI fill gaps, marked as guesses
169. Network that writes a wall list directly from raw data
170. Radio version of NeRF
171. Radio version of Gaussian splatting
172. Hide one stop and predict it from the others
173. Predict man B's scan from man A's walls
174. Three-colour map: wall, no wall, unknown
175. Let several readers vote

**Side walls, edges and shadows**

176. Double bounce where wall meets floor
177. Double bounce where wall meets ceiling
178. Double bounce where side wall meets back wall
179. Faint echo from a wall's end
180. Pairs of door edges about 0.9 m apart
181. Top edge of doors at 2.1 m
182. Edge of the floor slab
183. Beams under the slab
184. Regular spacing of the columns
185. Zigzag echo of the stairs
186. Pattern of the steel bars
187. Steel above the doors
188. Metal door frames
189. Weak patches in the back wall's echo, shadowed by inner walls
190. Back wall looks deeper where walls stand in front
191. Sudden jumps in the back wall's echo at side walls
192. Shadows cast by large furniture
193. Clear lanes from window to back wall
194. Use only signals that pass through windows
195. Use only signals that pass through doors
196. Bounce the signal off the neighbour's house
197. Bounce it off a metal sheet placed outside
198. Skim the signal along a side wall

**Moving things that reveal walls**

199. Track a walking person: walls are where they never cross
200. Mark doors where people pass through
201. Notice their echo weaken behind another wall
202. Notice their echo arrive later behind another wall
203. Use their mirror images in the walls
204. Use a ceiling fan as a beacon
205. Use a swinging door
206. Use curtains moved by air
207. Use a vibrating washing machine
208. Follow a pet's route
209. Follow a robot vacuum's route
210. Listen for water moving in the pipes
211. Use the water pump's vibration
212. Use a person's breathing as a beacon
213. Use footsteps shaking the floor
214. Use a passing car as a moving mirror
215. Officer walks behind the house with a reflector
216. Spinning reflector behind the house
217. Drone carries a blinking reflector behind the house
218. Blinking radio tag on the far side of the plot

**Signals already in the air**

219. Strength of the house's Wi-Fi outside
220. Fine details of that Wi-Fi signal
221. Phone signals from inside
222. Direction of Bluetooth devices
223. Smart meter signals
224. FM radio passing through the house
225. TV broadcast signals
226. 4G and 5G towers
227. GPS signals through the roof
228. Internet satellite signals
229. Airport radar signals
230. Cordless phone signals
231. Microwave oven leakage
232. Magnetic field of cables in the walls
233. Radio clicks from light switches
234. Radio noise from LED lamps
235. Wi-Fi distance timing
236. Signal direction measured from many spots
237. Cosmic particles (very slow)
238. Natural microwave glow of warm walls

**Other senses**

239. Heat camera: inner walls can leave stripes on the front
240. Heat camera at dawn
241. Heat camera after the cooling starts
242. Heat camera on the roof
243. Normal camera through windows
244. Long lens from several spots
245. Camera at night with the lights on
246. Laser scanner through windows
247. Which windows light up together
248. Laser that sees round corners by bouncing
249. Very sensitive laser through thin curtains
250. Ultrasound through an open window
251. Loudspeaker outside with a row of microphones
252. Laser reading window vibrations
253. Room size from its deep hum
254. Traffic noise passing through the house
255. Camera that shows sound
256. Vibration sensors in the street
257. Hammer blows on the street, timed
258. Ground waves bent by the foundations
259. Tiny gravity changes (very hard)
260. Magnetic sensor for steel
261. Metal-detector coils
262. Electric current through the soil
263. Ground radar on the pavement, for foundations
264. Terahertz waves through curtains
265. Fine cracks and stains on the front
266. Low sunlight showing bumps at the columns
267. Vents and pipes marking kitchens and bathrooms
268. Window size marking bathrooms and bedrooms

**What we know about UAE villas**

269. Statistics from many villa layouts
270. Minimum room sizes in the building code
271. Longest gap a floor slab can span
272. Majlis usually near the entrance
273. Maid's room usually near the kitchen
274. Tall window marking the stairs
275. Open sister villa from the same developer
276. Phone call with someone who knows the house
277. Property listing photos
278. Aerial photos from when it was being built
279. Old street photos
280. Roof drains and roof wall lines
281. Position of the water tank
282. Number of electricity meters

**Proving it**

283. Movable panel behind a real wall
284. Metal plate at a known distance, to calibrate
285. Real wall strength put into the simulator
286. Blind test: ten times in, ten times out
287. A confidence figure for every wall
288. Old parts of the map turn red
289. The tool tells the men where to walk next
290. Stop when more walking changes nothing
291. Check against a laser measure afterwards
292. One score from radar, heat and windows
293. Circular waves, far-apart heights and shadows together
294. Draw only upstairs, and mark downstairs "unknown" until proven

**I'd start with 98, 73 and 189.** They bring new information about whether a line is a real wall, while my failed attempts mostly filtered the same scans again. I can test all three in simulation on the rented card, without hardware or a decision from you.
