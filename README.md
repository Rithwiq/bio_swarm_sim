# 🐺 Bio-Inspired Swarm Hunting Simulator

An interactive 2D simulation exploring biologically-inspired swarm intelligence and cooperative hunting dynamics.

This project models collective behavior observed in ants, wolves, orcas, dragonflies, and flocking systems — including role specialization, containment dynamics, pursuit phases, and capture logic.

Built using Python, Pygame, and pygame_gui.

---

##  Features

### Swarm Modes
- 🐜 Ants – Pheromone-based stigmergic coordination
- 🐺 Wolves – Flank, drive, block hunting strategy
- 🐋 Orcas – Encirclement and containment ring formation
- 🪰 Dragonfly – Proportional navigation intercept hunting
- 🐦 Boids – Classic flocking dynamics

### Hunting State Machine (Pack FSM)
Swarm transitions dynamically between:
SEARCH → PURSUIT → ENCIRCLE → CONTAIN → ATTACK


### Containment Metric
Uses angular gap analysis around prey to compute a real-time containment score (0–1).

### Capture Logic
Prey must remain within attack distance for a sustained duration to be captured.

### Interactive Controls
- Switch swarm modes
- Toggle Goal / Prey mode
- Adjust swarm size (50–1000)
- Drop/remove obstacles live
- Toggle pheromone rendering
- Reset capture state

### Real-Time Telemetry
- Current pack phase
- Containment score
- Minimum predator distance
- Capture status

---

## Biological Concepts Modeled

- Role specialization
- Cooperative flanking
- Encirclement geometry
- Proportional navigation intercept
- Stigmergy (pheromone trails)
- Predator-prey dynamics
- Emergent behavior from local rules

---

## Installation

Clone the repository:

```bash
git clone <your-repo-url>
cd bio_swarm_sim

Create virtual environment:

python3 -m venv .venv
source .venv/bin/activate  
Install dependencies:
pip install -r requirements.txt
Run:
python -m sim.main
```
---

### Future Improvements (On-going)

- Line-of-sight occlusion
- Escape corridor prey logic
- Multi-prey schooling
- Energy/stamina models
- Phase-dependent aggression tuning
- 3D extension

---

### License

MIT License

---

### Author

Rithwiq Sunil Nair
Aerial Robotics Engineer, (UK/India)

---
