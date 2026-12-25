"""Thermal/optical hotspot centroid tracker with 2D constant-velocity Kalman filter."""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np


@dataclass
class LockTelemetry:
    frame: int
    raw_uv: Optional[Tuple[float, float]]
    filtered_uv: Tuple[float, float]
    los_angle_deg: Tuple[float, float]
    state: str


class KalmanTracker2D:
    """Constant-velocity 2D image-plane Kalman filter [u, v, du, dv]."""

    def __init__(self, dt: float = 1.0 / 30.0, process_var: float = 4.0, meas_var: float = 9.0) -> None:
        self.dt = dt
        self.F = np.array(
            [
                [1.0, 0.0, dt, 0.0],
                [0.0, 1.0, 0.0, dt],
                [0.0, 0.0, 1.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ],
            dtype=float,
        )
        self.H = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]], dtype=float)
        self.Q = process_var * np.eye(4, dtype=float)
        self.R = meas_var * np.eye(2, dtype=float)
        self.P = 500.0 * np.eye(4, dtype=float)
        self.x = np.zeros((4, 1), dtype=float)
        self.initialized = False

    def predict(self) -> Tuple[float, float]:
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        return float(self.x[0, 0]), float(self.x[1, 0])

    def update(self, z_uv: Tuple[float, float]) -> Tuple[float, float]:
        z = np.array([[z_uv[0]], [z_uv[1]]], dtype=float)
        if not self.initialized:
            self.x[0, 0], self.x[1, 0] = z_uv
            self.initialized = True
            return z_uv

        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(4) - K @ self.H) @ self.P
        return float(self.x[0, 0]), float(self.x[1, 0])


def detect_hotspot(frame: np.ndarray, threshold_sigma: float = 4.5) -> Optional[Tuple[float, float]]:
    """Intensity-weighted centroid of pixels exceeding background median + k*std."""
    med = float(np.median(frame))
    std = float(np.std(frame)) + 1e-6
    mask = frame > (med + threshold_sigma * std)
    if int(np.count_nonzero(mask)) < 4:
        return None

    ys, xs = np.nonzero(mask)
    weights = frame[ys, xs] - med
    w_sum = float(np.sum(weights))
    if w_sum <= 0.0:
        return None
    u = float(np.sum(xs * weights) / w_sum)
    v = float(np.sum(ys * weights) / w_sum)
    return u, v


def run_synthetic_demo(num_frames: int = 90) -> list[LockTelemetry]:
    """Simulates a thermal camera tracking a moving hotspot with brief smoke occlusion."""
    rng = np.random.default_rng(42)
    width, height = 320, 240
    fx, fy = 280.0, 280.0
    cx, cy = width / 2.0, height / 2.0

    tracker = KalmanTracker2D(dt=1.0 / 30.0)
    consecutive_hits = 0
    missed_frames = 0
    history: list[LockTelemetry] = []

    yy, xx = np.mgrid[0:height, 0:width]

    for k in range(num_frames):
        # Simulate background thermal noise
        img = rng.normal(loc=28.0, scale=1.8, size=(height, width))

        # True hotspot trajectory with a 6-frame smoke occlusion at frames 50..55
        occluded = 50 <= k <= 55
        if not occluded:
            true_u = 110.0 + 0.9 * k + 6.0 * math.sin(k * 0.12)
            true_v = 140.0 - 0.35 * k
            blob = 95.0 * np.exp(-((xx - true_u) ** 2 + (yy - true_v) ** 2) / (2.0 * 3.2 ** 2))
            img += blob

        raw = detect_hotspot(img)
        pred_uv = tracker.predict()
        if raw is not None:
            filt_uv = tracker.update(raw)
            consecutive_hits += 1
            missed_frames = 0
        else:
            filt_uv = pred_uv
            missed_frames += 1

        if missed_frames > 12:
            state = "ABORT_PULL_UP"
            consecutive_hits = 0
        elif consecutive_hits >= 10:
            state = "LOCKED"
        elif consecutive_hits > 0:
            state = "ACQUIRE"
        else:
            state = "LOITER"

        ang_x = math.degrees(math.atan2(filt_uv[0] - cx, fx))
        ang_y = math.degrees(math.atan2(filt_uv[1] - cy, fy))
        history.append(LockTelemetry(k, raw, filt_uv, (ang_x, ang_y), state))

    return history


def main() -> None:
    parser = argparse.ArgumentParser(description="Run FireDrone thermal hotspot target-lock simulation.")
    parser.add_argument("--frames", type=int, default=90)
    args = parser.parse_args()

    telemetry = run_synthetic_demo(args.frames)
    for row in telemetry[::10]:
        raw_str = f"({row.raw_uv[0]:5.1f}, {row.raw_uv[1]:5.1f})" if row.raw_uv else "   OCCLUDED   "
        print(
            f"frame {row.frame:3d} | raw {raw_str} | kalman ({row.filtered_uv[0]:5.1f}, {row.filtered_uv[1]:5.1f}) "
            f"| LOS ({row.los_angle_deg[0]:+5.1f}°, {row.los_angle_deg[1]:+5.1f}°) | {row.state}"
        )


if __name__ == "__main__":
    main()
