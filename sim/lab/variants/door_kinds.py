# four ground-floor inner doors, one kind each: glass, steel, slid half across, broken (lower 0.5 m gone)
F = {f["name"]: f for f in V.FURNITURE}
F["door_g_x_cross2_0"]["mat"] = "itu_glass"
F["door_g_x_cross2_1"]["mat"] = "itu_metal"
b = F["door_g_y_street0_0"]["box"]; F["door_g_y_street0_0"]["box"] = (b[0], b[1], b[2], (b[2] + b[3]) / 2, b[4], b[5])
b = F["door_g_y_back0_0"]["box"]; F["door_g_y_back0_0"]["box"] = (b[0], b[1], b[2], b[3], 0.5, b[5])
