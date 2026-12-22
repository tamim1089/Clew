# Seal combo: the house's own Wi-Fi flags rooms where somebody moves, our radar works on the rest

Partner: Zhu et al., NDSS 2020 (https://www.alphaxiv.org/abs/1810.10109). Signal: the Wi-Fi of devices inside, heard by one phone on the ground within 2 m outside. 11 offices and flats, 31 devices, 41 h; head count not stated. Measured by them: movement per room 86.8 %, 2.9 % false, per 5 s, one device per room, device rooms known. Still people not tested; pets can fool it.

Join: listen beside the radar. A walker flagged by Wi-Fi: the radar looks for him with sweep-to-sweep differences and keeps those seconds out of its breathing sum. Silent rooms get the long stare, because still people hide there.

Expected over 120 s (calculated from their rates, 5 s slots taken as independent): flag a room only after 3 moving slots of 24. Empty room flagged 3 %; room where somebody moves in 4 slots flagged 95 %. One slot would flag 51 % of empty rooms.

Each gives the other: Wi-Fi reaches far rooms our radar misses; radar gives depth and hears breathing, which Wi-Fi never does.

What kills it: fewer than 1 packet a second heard through 20 cm block (their rate fell to 69 % at 1); nobody moves; police may not listen; villa routers reaching several rooms.

Cheapest test: laptop in monitor mode outside one plastered block wall, phone and TV inside, one person walks, sits, lies; 30 minutes, then the same empty.
