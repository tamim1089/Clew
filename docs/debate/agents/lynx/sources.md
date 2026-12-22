# Lynx sources. All opened tonight unless marked.

| Source | How much | The sentence that mattered | Link |
|---|---|---|---|
| TDRA UWB and SRD rules V5.0, 30 Oct 2023 | part (art. 3, 4.1 tables, 4.5, pages 5 to 13, 23 to 25) | radiodetermination 2400 to 2483.5 MHz, 25 mW e.i.r.p., EN 300 440 | https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/UWB-and-SRD-Regulations-50.ashx |
| TDRA rules V4.0 (local text) | part | same 25 mW line; generic UWB table | results/oneside/around/people/colab_copy/paper_texts/tdra.txt |
| ETSI EN 302 066 V2.2.1 | part (pages 1, 3, 4, 6 to 11, 13, 17, 22, 26) | wall radar works within 1 m of the wall; not from aircraft | https://www.etsi.org/deliver/etsi_en/302000_302099/302066/02.02.01_60/en_302066v020201p.pdf |
| Boudot and Rubiola, phase noise in amplifiers | part (pages 1 to 17, not the figures) | flicker does not fall with more power; table 1, -105 to -141.5 dB at 1 Hz | https://arxiv.org/abs/1001.2047 |
| Kristensen et al., monostatic Wi-Fi with analog cancelling | full (5 pages) | 42 dB cancelling from a second transmit output, stable 30 minutes | https://arxiv.org/abs/2412.08612 |
| Yamamoto, direct path as reference in Wi-Fi radar | part (pages 1 to 3, 6, 9, 10, 12) | the still direct path gives phase reference; breathing seen at 6.1 m bistatic range | https://arxiv.org/abs/2602.05344 |
| Liu et al., SA-WiSense | part (pages 1 to 5, 9, 10) | ratios between tones cancel common phase and gain noise | https://arxiv.org/abs/2507.17623 |
| Golovin and Krause, adaptive submodularity | part (pages 1, 2, 6, 7, 10, 11, 16, 17) | greedy choice reaches 63 % of the best when gains diminish | https://arxiv.org/abs/1003.3967 |
| Antenna prices (L-com, Seeed, WiMo, Tindie) | search summary only | about 10 to 85 USD patch, 20 to 320 USD Vivaldi | web search |
| PlutoSDR slow time phase noise | search summary only | no measured figure at 0.2 to 10 Hz found (searched "ADALM-Pluto loopback phase stability 1 Hz" and "SDR phase noise 1 Hz vital sign") | web search |

Calculations: sim/lab/lynx_ruler.py, lynx_errors.py, lynx_forward.py, lynx_places.py, lynx_pairs.py. Output in lynx/results.txt.
