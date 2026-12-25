# Controlled Validation & Bench Testing Protocol

To validate terminal target-locking accuracy safely without open-flame hazards or destructive airframe loss, testing is staged across three progressively realistic phases:

## Phase 1 — Software-in-the-Loop (SITL) Simulation
- Run `src/guidance_sim.py` across randomized initial altitudes ($40\text{–}120\text{ m}$), horizontal offsets ($60\text{–}180\text{ m}$), and crosswind vectors ($0\text{–}6\text{ m/s}$).
- Acceptance criterion: terminal miss distance $< 0.5\text{ m}$ with zero acceleration-saturation instability.

## Phase 2 — Deactivated-Airframe Point Heat-Source Bench Test
- **Hardware State:** Propellers removed, motor ESC power disconnected, companion computer and sensor gimbal powered via bench supply.
- **Target Proxy:** A controlled, localized point heat source (e.g., lit cigarette tip or heated resistor element) positioned at $1.5\text{–}4.0\text{ m}$ range in front of the airframe.
- **Procedure:**
  1. Sweep the deactivated airframe smoothly in yaw and pitch while logging detected centroid coordinates, Kalman innovation residuals, and commanded PN steering vectors.
  2. Introduce momentary hand/smoke occlusion ($0.2\text{–}0.5\text{ s}$) to confirm Kalman coasting and safe abort transition if occlusion exceeds the timeout threshold.
  3. Verify steering command polarity (left/right, up/down) against physical airframe orientation before any flight test.

## Phase 3 — Tethered / Geofenced Flight Verification (Non-Impact Pull-Up)
- Execute approach trajectories with a mandatory **hard altitude floor** ($z_{\text{floor}} = 10\text{ m}$) so the airframe automatically pulls up into `LOITER` after demonstrating stable lock-on and descent alignment.
