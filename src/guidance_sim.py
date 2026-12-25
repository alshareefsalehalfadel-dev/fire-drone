"""3D Proportional Navigation (PN) terminal dive trajectory simulator."""

from __future__ import annotations

import argparse
from dataclasses import dataclass

import numpy as np


@dataclass
class SimResult:
    intercepted: bool
    time_sec: float
    miss_distance_m: float
    max_accel_mps2: float
    steps: int


def simulate_terminal_dive(
    init_range_m: float = 110.0,
    init_alt_m: float = 65.0,
    cruise_speed_mps: float = 22.0,
    nav_gain: float = 4.0,
    max_lat_accel_mps2: float = 25.0,
    wind_xyz: tuple[float, float, float] = (2.5, -1.0, 0.0),
    dt: float = 0.01,
    max_time_sec: float = 20.0,
) -> SimResult:
    """Simulates a 3D True Proportional Navigation dive onto a stationary fire hotspot at (0, 0, 0)."""
    target_pos = np.array([0.0, 0.0, 0.0], dtype=float)
    drone_pos = np.array([-init_range_m, 12.0, init_alt_m], dtype=float)

    # Initial velocity pointed roughly toward target with slight lateral offset
    los_init = target_pos - drone_pos
    los_dir = los_init / np.linalg.norm(los_init)
    drone_vel = los_dir * cruise_speed_mps
    wind = np.array(wind_xyz, dtype=float)

    min_dist = float("inf")
    max_accel = 0.0
    steps = int(max_time_sec / dt)

    for step in range(1, steps + 1):
        r = target_pos - drone_pos
        dist = float(np.linalg.norm(r))
        if dist < min_dist:
            min_dist = dist

        if dist <= 0.45:
            return SimResult(True, step * dt, dist, max_accel, step)

        v_rel = -drone_vel  # stationary ignition source
        r_hat = r / max(dist, 1e-6)
        v_closing = -float(np.dot(r_hat, v_rel))

        # 3D Line-of-Sight angular rate vector
        omega = np.cross(r, v_rel) / max(dist * dist, 1e-6)
        a_cmd = nav_gain * max(v_closing, 0.0) * np.cross(omega, r_hat)

        # Clamp to aerodynamic/structural acceleration envelope
        a_norm = float(np.linalg.norm(a_cmd))
        if a_norm > max_lat_accel_mps2:
            a_cmd = a_cmd * (max_lat_accel_mps2 / a_norm)
            a_norm = max_lat_accel_mps2
        if a_norm > max_accel:
            max_accel = a_norm

        # Integrate velocity + crosswind disturbance and maintain terminal airspeed
        drone_vel = drone_vel + a_cmd * dt
        speed = float(np.linalg.norm(drone_vel))
        if speed > 1e-6:
            drone_vel = drone_vel * (cruise_speed_mps / speed)

        drone_pos = drone_pos + (drone_vel + wind * 0.15) * dt

        if drone_pos[2] <= 0.0:
            final_dist = float(np.linalg.norm(target_pos - drone_pos))
            return SimResult(final_dist <= 0.5, step * dt, min(min_dist, final_dist), max_accel, step)

    return SimResult(False, max_time_sec, min_dist, max_accel, steps)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate 3D Proportional Navigation terminal dive.")
    parser.add_argument("--range", type=float, default=110.0, help="Initial horizontal range (m)")
    parser.add_argument("--altitude", type=float, default=65.0, help="Initial loiter altitude (m)")
    parser.add_argument("--speed", type=float, default=22.0, help="Airspeed (m/s)")
    parser.add_argument("--nav-gain", type=float, default=4.0, help="Proportional navigation constant N")
    parser.add_argument("--wind-x", type=float, default=2.5, help="Crosswind X component (m/s)")
    args = parser.parse_args()

    res = simulate_terminal_dive(
        init_range_m=args.range,
        init_alt_m=args.altitude,
        cruise_speed_mps=args.speed,
        nav_gain=args.nav_gain,
        wind_xyz=(args.wind_x, -1.0, 0.0),
    )
    status = "INTERCEPT" if res.intercepted else "MISS"
    print(
        f"[FireDrone PN Sim] {status} | time={res.time_sec:.2f}s | "
        f"miss_dist={res.miss_distance_m:.3f}m | peak_lat_accel={res.max_accel_mps2:.2f}m/s^2"
    )


if __name__ == "__main__":
    main()
