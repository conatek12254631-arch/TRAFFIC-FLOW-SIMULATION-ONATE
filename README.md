# Traffic Flow Simulation (Mesa)

## Overview
This project uses the [Mesa](https://mesa.readthedocs.io/en/stable/) agent-based modeling framework in Python to simulate traffic flow on a single-lane road. Cars are modeled as agents that move forward if the road ahead is clear, or slow down if blocked. The simulation demonstrates how congestion naturally emerges as car density increases.

---

## Objectives
- Model cars, traffic lights, and pedestrians as agents.
- Show how traffic signals control flow.
- Visualize congestion and waiting times.

---

## Project Structure
```
TrafficFlow-Simulation/
│
├── agents.py      # Defines CarAgent class
├── model.py       # TrafficModel setup
├── server.py      # Visualization server
├── run.py         # Entry point to launch simulation
└── README.md      # This file
```

---

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup
1. Clone or navigate to the project directory:
```bash
cd TRAFFIC-FLOW-SIMULATION-ONATE
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

3. Install Mesa and dependencies:
```bash
pip install mesa
```

---

## Running the Simulation

### Launch the Visualization Server
```bash
python run.py
```

The simulation will start and open a browser window (typically at `http://localhost:8521`) where you can:
- **View** the traffic simulation in real-time
- **Adjust parameters** (road length, number of cars) using sliders
- **Control** the simulation (play, pause, reset)
- **Observe** how traffic patterns emerge

---

## Key Features

### CarAgent (agents.py)
- **Speed Control**: Agents accelerate to a desired speed when the road is clear
- **Collision Avoidance**: Agents slow down when approaching other cars (safe distance = 2 cells)
- **Realistic Behavior**: Gradual acceleration/deceleration simulates real traffic dynamics

### TrafficModel (model.py)
- **Circular Road**: The road wraps around (torus topology) for continuous flow
- **Random Agent Activation**: Cars are activated in random order each step
- **Statistics Collection**: Tracks average speed, density, and other metrics

### Visualization (server.py)
- **Dark-themed dashboard** with 5 real-time panels:
  - **Road View**: Live visualization of vehicles, traffic lights, and pedestrians
  - **Traffic Metrics**: Average speed & density over time
  - **Vehicle Distribution**: Count of each vehicle type
  - **Speed Histogram**: Distribution of vehicle speeds
  - **👥 Pedestrian Analytics**: Wait times and crossing completion rates
- **Color Coding**: 
  - Regular cars: Green (fast) to Red (slow)
  - Trucks: Cyan (fast) to Blue (slow)
  - Sport cars: Yellow (fast) to Orange (slow)
  - Traffic lights: 🟢 Green, 🟡 Yellow, 🔴 Red
  - Pedestrians: Purple (waiting) to Cyan (crossing)
- **Real-time Monitoring**: Watch congestion patterns and pedestrian behavior

---

## Vehicle Types

The simulation includes three different vehicle types:

### 🚗 Regular Car
- **Speed**: Moderate (0-5 cells/step)
- **Color**: Red → Green (slow → fast)
- **Behavior**: Standard traffic rules
- **Percentage**: ~70% of traffic

### 🚛 Truck
- **Speed**: Slower (0-3 cells/step)
- **Color**: Blue → Cyan
- **Behavior**: Needs more safe distance
- **Percentage**: ~15% of traffic

### 🏎️ Sport Car
- **Speed**: Faster (0-7 cells/step)
- **Color**: Orange/Yellow
- **Behavior**: More aggressive, shorter safe distance
- **Percentage**: ~15% of traffic

### 🚦 Traffic Lights
- Random placement on the road
- Cycle: Green → Yellow → Red
- Create realistic congestion waves
- Control pedestrian crossing

### 👥 Pedestrians
- Wait at crossing points
- Cross only when traffic light is RED (cars stopped)
- Color: Purple (waiting) → Cyan (crossing)
- Cumulative wait time tracking

---

## How It Works

1. **Initialization**: Different vehicle types and pedestrians are placed across the circular road
2. **Each Step**:
   - Traffic lights cycle through green, yellow, and red states
   - Vehicles check distance to others ahead and adjust speed
   - Pedestrians wait at crossing points
   - When a traffic light turns red, pedestrians safely cross
   - Vehicles move forward by their current speed
   - Statistics are collected on speed, density, and wait times
3. **Emergent Behavior**: 
   - Realistic congestion waves from vehicle interactions
   - Traffic light synchronization affects overall flow
   - Pedestrian crossings create additional traffic bottlenecks

## Features
- 🚗 Car agents follow lanes and stop at red lights.
- 🚦 Traffic light agents cycle through green/yellow/red.
- 🚶 Pedestrian agents cross only when signals allow.
- 📊 Data logging of wait times and throughput.

---

## Observations

- **Low Density** (few cars): Free flow, cars travel at desired speed, pedestrians cross quickly
- **Moderate Density**: Occasional slowdowns and speed adjustments, longer pedestrian wait times
- **High Density** (many cars): Significant congestion, longer pedestrian wait times, traffic waves

### Pedestrian Behavior:
- Pedestrians waiting for red light accumulate with increased car traffic
- Longer red light duration allows more pedestrians to cross safely
- Pedestrian crossings can increase overall congestion by blocking car flow

---

## Customization

### Modify Car Behavior
Edit `agents.py`:
- `MAX_SPEED`: Maximum speed for cars
- `SAFE_DISTANCE`: Minimum distance between cars
- `desired_speed`: Individual car preferences

### Modify Traffic Light Behavior
Edit `agents.py` in `TrafficLight` class:
- `green_duration`: Steps for green light (default: 50)
- `yellow_duration`: Steps for yellow light (default: 10)
- `red_duration`: Steps for red light (default: 50)

### Modify Pedestrian Behavior
Edit `agents.py` in `PedestrianAgent` class:
- `CROSSING_TIME`: Steps required to safely cross (default: 15)
- Crossing logic in `_check_crossing_signal()` method

### Modify Road Parameters
Edit `run.py` when calling `TrafficModel()`:
- `road_length`: Length of the circular road
- `car_count`: Number of vehicle agents
- `width` / `height`: Grid dimensions for visualization
- Number of pedestrians (edit `_create_cars()` in `model.py`)

---

## Dependencies
- **Mesa**: Agent-based modeling framework
- **Matplotlib**: Visualization and animation
- **NumPy**: (installed with Mesa)

---

## Troubleshooting

**Server won't start?**
- Ensure Mesa is installed: `pip install mesa`
- Check if port 8521 is available

**Visualization not updating?**
- Refresh the browser
- Check console logs for errors

---

## Future Enhancements
- ✅ Pedestrian agents with crossing behavior
- Multiple lanes with lane-changing behavior
- Traffic light optimization algorithms
- Different car types (trucks, motorcycles) ✅
- Machine learning for traffic optimization
- Data export for detailed analysis
- Bicycle agents
- Public transportation (buses)

---

## License
MIT License - feel free to modify and use this project

---

## References
- [Mesa Documentation](https://mesa.readthedocs.io/)
- [Agent-Based Modeling](https://en.wikipedia.org/wiki/Agent-based_model)