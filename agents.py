"""
Agent classes for the Traffic Flow Simulation.
"""

from mesa import Agent
import random


class CarAgent(Agent):
    """
    A car agent that moves along a single-lane road.
    
    Cars follow simple rules:
    - Move forward if the road ahead is clear
    - Slow down if blocked by another car
    - Try to maintain desired speed
    """
    
    MAX_SPEED = 5
    SAFE_DISTANCE = 2
    AGENT_TYPE = "car"
    
    def __init__(self, model, desired_speed=None, color="standard"):
        """
        Initialize a CarAgent.
        
        Args:
            model: The TrafficModel instance
            desired_speed: Desired speed (0-MAX_SPEED). Random if None.
            color: Visual color type
        """
        super().__init__(model)
        self.desired_speed = desired_speed or random.uniform(2, self.MAX_SPEED)
        self.current_speed = self.desired_speed
        self.color = color
        self.road_pos = 0  # Position on the circular road (0 to road_length)
        
    def step(self):
        """Move the car one step forward, adjusting speed based on traffic ahead."""
        car_ahead_distance = self._get_distance_to_car_ahead()
        
        if car_ahead_distance is not None:
            if car_ahead_distance <= self.SAFE_DISTANCE:
                self.current_speed = max(0, car_ahead_distance - 1)
            else:
                self.current_speed = min(self.desired_speed, self.current_speed + 0.5)
        else:
            self.current_speed = min(self.desired_speed, self.current_speed + 0.5)
        
        self._move_forward()
    
    def _get_distance_to_car_ahead(self):
        """Calculate distance to the nearest car ahead."""
        current_position = self.road_pos
        
        for distance in range(1, self.MAX_SPEED + 2):
            next_position = (current_position + distance) % self.model.road_length
            
            for agent in self.model.schedule.agents:
                if isinstance(agent, CarAgent) and hasattr(agent, 'road_pos') and agent.road_pos == next_position:
                    return distance
        
        return None
    
    def _move_forward(self):
        """Move the car forward by current_speed cells."""
        self.road_pos = (self.road_pos + int(self.current_speed)) % self.model.road_length


class TruckAgent(CarAgent):
    """A larger, slower truck agent."""
    
    MAX_SPEED = 3  # Slower than cars
    SAFE_DISTANCE = 3  # Needs more space
    AGENT_TYPE = "truck"
    
    def __init__(self, model, desired_speed=None):
        super().__init__(model, desired_speed or random.uniform(1.5, self.MAX_SPEED), color="truck")


class SportCarAgent(CarAgent):
    """A faster, more aggressive car agent."""
    
    MAX_SPEED = 7  # Faster than regular cars
    SAFE_DISTANCE = 1  # Keeps shorter distance
    AGENT_TYPE = "sport"
    
    def __init__(self, model, desired_speed=None):
        super().__init__(model, desired_speed or random.uniform(4, self.MAX_SPEED), color="sport")


class TrafficLight(Agent):
    """A traffic light obstacle on the road."""
    
    AGENT_TYPE = "light"
    
    def __init__(self, model):
        super().__init__(model)
        self.state = "green"  # green, yellow, or red
        self.step_count = 0
        self.green_duration = 50
        self.yellow_duration = 10
        self.red_duration = 50
        self.road_pos = 0  # Position on the circular road
    
    def step(self):
        """Cycle through traffic light states."""
        self.step_count += 1
        
        if self.state == "green" and self.step_count >= self.green_duration:
            self.state = "yellow"
            self.step_count = 0
        elif self.state == "yellow" and self.step_count >= self.yellow_duration:
            self.state = "red"
            self.step_count = 0
        elif self.state == "red" and self.step_count >= self.red_duration:
            self.state = "green"
            self.step_count = 0


class PedestrianAgent(Agent):
    """A pedestrian agent that crosses the road at traffic lights."""
    
    AGENT_TYPE = "pedestrian"
    CROSSING_TIME = 15  # Steps needed to cross
    
    def __init__(self, model):
        """
        Initialize a PedestrianAgent.
        
        Args:
            model: The TrafficModel instance
        """
        super().__init__(model)
        self.road_pos = 0  # Position on the circular road
        self.is_crossing = False  # Currently crossing
        self.can_cross = False  # Signal is green for pedestrians (car red light)
        self.crossing_progress = 0  # Steps crossed so far
        self.waiting_time = 0  # Cumulative wait time
        self.total_wait_time = 0  # Total wait time for this crossing
        self.has_crossed = False  # Completed crossing
    
    def step(self):
        """
        Step the pedestrian: wait for signal or cross.
        """
        if not self.is_crossing:
            self.waiting_time += 1
        
        # Check if we can start crossing (when car light is red)
        self._check_crossing_signal()
        
        if self.is_crossing:
            self.crossing_progress += 1
            
            # Complete crossing after enough steps
            if self.crossing_progress >= self.CROSSING_TIME:
                self.is_crossing = False
                self.crossing_progress = 0
                self.has_crossed = True
                self.total_wait_time = self.waiting_time
                self.waiting_time = 0
    
    def _check_crossing_signal(self):
        """Check if pedestrian can cross (when traffic light is red for cars)."""
        if self.is_crossing or self.has_crossed:
            return
        
        # Find nearest traffic light
        for agent in self.model.schedule.agents:
            if isinstance(agent, TrafficLight):
                # Can only cross when car light is red
                if agent.state == "red":
                    self.can_cross = True
                    self.is_crossing = True
                    self.crossing_progress = 0
                    return
        
        self.can_cross = False

