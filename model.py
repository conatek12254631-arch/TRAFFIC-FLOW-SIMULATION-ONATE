"""
TrafficModel for the Traffic Flow Simulation.
"""

from mesa import Model
from mesa.space import MultiGrid
from agents import CarAgent, TruckAgent, SportCarAgent, TrafficLight, PedestrianAgent
import statistics
import random


class SimpleScheduler:
    """A simple random activation scheduler."""
    
    def __init__(self):
        self.agents = []
        self._step_count = 0
    
    def add(self, agent):
        """Add an agent to the scheduler."""
        self.agents.append(agent)
    
    def step(self):
        """Execute one step: activate all agents in random order."""
        # Shuffle agents for random activation
        random.shuffle(self.agents)
        
        # Step each agent
        for agent in self.agents:
            agent.step()
        
        self._step_count += 1
    
    def get_agent_count(self):
        """Return number of agents."""
        return len(self.agents)


class TrafficModel(Model):
    """
    A model representing traffic flow on a single-lane road.
    
    The road is circular (wraps around). Cars are initialized
    randomly and move according to traffic rules.
    """
    
    def __init__(self, road_length=100, car_count=30, width=10, height=10):
        """
        Initialize the TrafficModel.
        
        Args:
            road_length: Length of the road
            car_count: Number of cars to simulate
            width: Width of visualization grid
            height: Height of visualization grid
        """
        super().__init__()
        
        self.road_length = road_length
        self.car_count = car_count
        self.width = width
        self.height = height
        self.steps = 0
        
        # Create grid (single lane, but we use grid for visualization positioning)
        self.grid = MultiGrid(width, height, torus=False)
        
        # Create scheduler
        self.schedule = SimpleScheduler()
        
        # Data collection
        self.datacollector_data = []
        
        # Statistics tracking
        self.car_wait_times = []  # Track car wait times at lights
        self.pedestrian_wait_times = []  # Track pedestrian wait times
        self.pedestrian_crossing_count = 0  # Number of completed crossings
        
        # Create cars
        self._create_cars()
    
    def _create_cars(self):
        """Create and place different types of vehicles on the road."""
        cars_created = 0
        
        for i in range(self.car_count):
            # Vary agent types
            rand = random.random()
            
            position = i * (self.road_length // self.car_count)
            
            if rand < 0.7:  # 70% regular cars
                agent = CarAgent(self)
            elif rand < 0.85:  # 15% trucks
                agent = TruckAgent(self)
            else:  # 15% sport cars
                agent = SportCarAgent(self)
            
            agent.road_pos = position

            self.schedule.add(agent)
            cars_created += 1
        
        # Add 2-3 traffic lights randomly on the road
        num_lights = random.randint(2, 3)
        for _ in range(num_lights):
            light = TrafficLight(self)
            light.road_pos = random.randint(0, self.road_length - 1)
            self.schedule.add(light)
        
        # Add 3-5 pedestrians waiting to cross
        num_pedestrians = random.randint(3, 5)
        for _ in range(num_pedestrians):
            pedestrian = PedestrianAgent(self)
            # Place pedestrians at positions near traffic lights
            pedestrian.road_pos = random.randint(0, self.road_length - 1)
            self.schedule.add(pedestrian)
    
    def step(self):
        """Execute one step of the model."""
        self.schedule.step()
        self._collect_data()
    
    def _collect_data(self):
        """Collect statistics from current step."""
        speeds = [car.current_speed for car in self.schedule.agents 
                  if isinstance(car, CarAgent)]
        
        if speeds:
            avg_speed = statistics.mean(speeds)
        else:
            avg_speed = 0
        
        # Collect pedestrian statistics
        completed_crossings = sum(1 for ped in self.schedule.agents 
                                 if isinstance(ped, PedestrianAgent) and ped.has_crossed)
        self.pedestrian_crossing_count = completed_crossings
        
        # Collect wait times
        for ped in self.schedule.agents:
            if isinstance(ped, PedestrianAgent) and ped.has_crossed:
                self.pedestrian_wait_times.append(ped.total_wait_time)
        
        data = {
            'step': self.steps,
            'average_speed': avg_speed,
            'car_count': self.car_count,
            'density': self.car_count / self.road_length,
            'pedestrians_crossed': completed_crossings
        }
        self.datacollector_data.append(data)
        self.steps += 1
    
    def get_statistics(self):
        """
        Get current traffic statistics.
        
        Returns:
            dict: Contains average_speed, min_speed, max_speed, density
        """
        speeds = [car.current_speed for car in self.schedule.agents 
                  if isinstance(car, CarAgent)]
        
        if not speeds:
            return {
                'average_speed': 0,
                'min_speed': 0,
                'max_speed': 0,
                'density': 0
            }
        
        return {
            'average_speed': statistics.mean(speeds),
            'min_speed': min(speeds),
            'max_speed': max(speeds),
            'density': self.car_count / self.road_length
        }
