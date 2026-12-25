# Autonomous Loitering Firefighting Drone — Terminal Target-Locking System

Engineering research documentation, embedded guidance architecture, and simulation software for an **autonomous loitering wildfire-suppression UAV** designed to detect localized ignition hotspots, lock onto the thermal centroid, and execute a direct-impact fire-retardant dive.

**Author:** Al-Sharif Saleh Al-Fadel  
**Program:** Computer Engineering Graduation Project — Arab Academy for Science, Technology and Maritime Transport (AASTMT)

---

## Core Concept

Conventional aerial firefighting requires manned aircraft, high-altitude drop clearance, and wide dispersion patterns that lose effectiveness in steep terrain or early-stage forest ignitions. This system explores an **autonomous loitering airframe** capable of:

1. **Loiter & Search:** Patrols a bounded geofenced sector while scanning a downward/forward thermal + optical field of view.
2. **Ignition Target-Lock:** Segments high-intensity localized heat signatures and stabilizes the line-of-sight (LOS) centroid through a constant-velocity Kalman filter.
3. **Terminal Dive Guidance:** Transitions into a Proportional Navigation (PN) terminal dive upon multi-frame lock confirmation and human-in-the-loop arming authorization.
4. **Direct-Impact Suppression:** Delivers an encapsulated dry-chemical / fire-retardant payload directly at the ignition base to arrest spread before crown-fire escalation.

---

## Repository Structure

```text
fire-drone/
├── README.md
├── docs/
│   ├── SYSTEM_ARCHITECTURE.md   # Avionics, sensor fusion, latency budget, failsafe interlocks
│   ├── TERMINAL_GUIDANCE.md     # 3D Proportional Navigation (PN) & Kalman state estimation
│   └── VALIDATION_PROTOCOL.md   # Controlled non-destructive bench & deactivated-drone tests
├── src/
│   ├── target_lock.py           # Thermal/optical hotspot tracker + 2D Kalman LOS estimator
│   └── guidance_sim.py          # 3D Proportional Navigation terminal dive trajectory simulator
├── requirements.txt
├── LICENSE
└── .gitignore
```

---

## Quick Start (Simulation)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the 3D Terminal Guidance Simulator

```bash
python src/guidance_sim.py --altitude 65 --range 110 --nav-gain 4.0 --wind-x 2.5
```

### 3. Run the Thermal Hotspot Target-Lock Demo

```bash
python src/target_lock.py --frames 90
```

---

## Safety & Non-Destructive Testing Scope

All software and documentation in this repository are strictly for **academic wildfire-suppression research and non-destructive simulation**. Hardware bench tests follow the protocol in [docs/VALIDATION_PROTOCOL.md](docs/VALIDATION_PROTOCOL.md) using a deactivated airframe (propellers removed / ESC disarmed) and a controlled point heat source.

## License

MIT License — see [LICENSE](LICENSE).
