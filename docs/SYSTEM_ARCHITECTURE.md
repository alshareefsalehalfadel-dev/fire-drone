# System Architecture — Autonomous Firefighting UAV

## 1. Subsystem Decomposition

| Subsystem | Role | Key Interfaces |
| :--- | :--- | :--- |
| **Perception Module** | LWIR thermal sensor + RGB optical camera for hotspot detection and false-positive rejection (sun glint vs. combustion) | SPI / CSI → Edge Companion Computer |
| **Target-Lock & Estimation** | Connected-component hotspot segmentation, temporal persistence gating, and 2D Kalman LOS tracking | Internal IPC (`>= 30 Hz`) |
| **Guidance & State Machine** | Mode management (`LOITER → ACQUIRE → LOCKED → TERMINAL → ABORT`) and 3D Proportional Navigation command generation | MAVLink (`SET_ATTITUDE_TARGET` / `SET_POSITION_TARGET`) |
| **Flight Controller (FCU)** | Low-level attitude stabilization, IMU/EKF2 state estimation, ESC PWM/DShot motor actuation | UART (`921600 baud`) |
| **Safety & Geofence Interlock** | Independent RC override, geofence boundary monitor, battery/link failsafe, and dual-key arming gate | Dedicated RC receiver + hardware kill switch |

---

## 2. End-to-End Edge Latency Budget

For stable terminal dive convergence at $18\text{–}25\text{ m/s}$ closing velocity, total sensor-to-actuator latency is budgeted under **45 ms**:

- Frame capture & DMA readout: `<= 12 ms`
- Hotspot thresholding & centroid extraction: `<= 6 ms`
- Kalman prediction/update & LOS rate calculation: `<= 2 ms`
- PN guidance law + MAVLink serialization: `<= 5 ms`
- FCU inner attitude loop response: `<= 20 ms`

---

## 3. False-Positive Rejection Pipeline

1. **Radiometric Thresholding:** Rejects pixels below minimum combustion temperature delta relative to local background median.
2. **Morphological Area Gating:** Filters single-pixel sensor noise and excessively large solar reflections.
3. **Temporal Persistence ($N$-of-$M$ Lock):** Requires a candidate hotspot to remain within the Kalman innovation gate for $K \ge 10$ consecutive frames before transitioning from `ACQUIRE` to `LOCKED`.
4. **Abort Criteria:** Automatic pull-up to safe loiter altitude if lock is lost for $> 0.4\text{ s}$, geofence is breached, or operator override is triggered.
