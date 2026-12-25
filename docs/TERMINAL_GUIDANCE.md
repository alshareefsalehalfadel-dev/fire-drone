# Terminal Guidance & State Estimation

## 1. Line-of-Sight (LOS) Target Estimation

Given a calibrated camera with focal lengths $(f_x, f_y)$ and principal point $(c_x, c_y)$, a detected thermal centroid $(u, v)$ maps to normalized camera-frame bearing angles:

$$\theta_x = \arctan\!\left(\frac{u - c_x}{f_x}\right), \qquad \theta_y = \arctan\!\left(\frac{v - c_y}{f_y}\right)$$

A discrete-time constant-velocity **Kalman Filter** tracks the image-plane state vector:

$$\mathbf{x}_k = \begin{bmatrix} u_k & v_k & \dot{u}_k & \dot{v}_k \end{bmatrix}^T$$

This smooths sensor jitter and bridges brief smoke occlusions during the dive.

---

## 2. 3D Proportional Navigation (PN) Guidance Law

Let $\mathbf{r} = \mathbf{p}_t - \mathbf{p}_d$ be the relative position vector from the drone $\mathbf{p}_d$ to the ignition target $\mathbf{p}_t$, and $\mathbf{v}_r = \mathbf{v}_t - \mathbf{v}_d$ be the relative velocity vector (for a stationary fire hotspot, $\mathbf{v}_t = \mathbf{0}$).

The closing speed $V_c$ and Line-of-Sight rotation rate vector $\boldsymbol{\Omega}$ are:

$$V_c = -\frac{\mathbf{r} \cdot \mathbf{v}_r}{\|\mathbf{r}\|}, \qquad \boldsymbol{\Omega} = \frac{\mathbf{r} \times \mathbf{v}_r}{\|\mathbf{r}\|^2}$$

The commanded lateral acceleration under True 3D Proportional Navigation with navigation constant $N \in [3, 5]$ is:

$$\mathbf{a}_{\text{cmd}} = N \, V_c \, \left(\boldsymbol{\Omega} \times \frac{\mathbf{r}}{\|\mathbf{r}\|}\right)$$

Commanded acceleration is clamped to the airframe's structural and aerodynamic envelope $\|\mathbf{a}_{\text{cmd}}\| \le a_{\max}$ before conversion into pitch/roll/thrust setpoints for the flight controller.

---

## 3. Guidance State Machine

```text
[IDLE] -> [LOITER] -> [ACQUIRE] -> [LOCKED] -> [TERMINAL_DIVE]
                          ^            |               |
                          |            v               v
                          +-------- [ABORT / SAFE PULL-UP]
```

- **`TERMINAL_DIVE`** requires both `LOCKED` persistence and an active operator arming permission flag.
- Any loss of target confidence or manual RC stick input transitions immediately to **`ABORT / SAFE PULL-UP`**.
