"""
Visualization server for the Traffic Flow Simulation.
Beautiful matplotlib-based visualization with multiple car types and traffic lights.
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle, Circle
from matplotlib.lines import Line2D
from model import TrafficModel
from agents import CarAgent, TruckAgent, SportCarAgent, TrafficLight, PedestrianAgent
import numpy as np
import statistics


def get_agent_color(agent):
    """Return color and marker based on agent type and speed."""
    if isinstance(agent, TrafficLight):
        # Traffic light colors: red, yellow, green
        if agent.state == "red":
            return "#FF0000", "X"
        elif agent.state == "yellow":
            return "#FFAA00", "X"
        else:  # green
            return "#00AA00", "X"
    
    if isinstance(agent, PedestrianAgent):
        # Pedestrians: purple when waiting, cyan when crossing
        if agent.is_crossing:
            return "#00FFFF", "^"  # Cyan, crossing
        else:
            return "#AA00FF", "v"  # Purple, waiting
    
    # Color based on speed (faster = greener)
    speed_ratio = agent.current_speed / agent.MAX_SPEED
    
    if isinstance(agent, SportCarAgent):
        # Yellow to orange for sport cars
        return (1, 0.5 + 0.3 * speed_ratio, 0), "o"
    elif isinstance(agent, TruckAgent):
        # Blue to cyan for trucks
        return (0, 0.3 + 0.2 * speed_ratio, 1), "s"
    else:
        # Red to green for regular cars
        red = max(0, 1 - speed_ratio)
        green = speed_ratio
        return (red, green, 0.3), "o"


def visualize_simulation(steps=300, road_length=100, car_count=30):
    """
    Visualize the traffic simulation using matplotlib.
    
    Args:
        steps: Number of simulation steps to run
        road_length: Length of the road
        car_count: Number of cars
    """
    # Create model
    model = TrafficModel(road_length=road_length, car_count=car_count)
    
    # Set up the plot with white background
    fig = plt.figure(figsize=(16, 12), facecolor='white')
    
    gs = fig.add_gridspec(4, 2, hspace=0.35, wspace=0.3)
    ax1 = fig.add_subplot(gs[0, :])  # Road visualization
    ax2 = fig.add_subplot(gs[1, :])  # Statistics
    ax3 = fig.add_subplot(gs[2, 0])  # Agent types
    ax4 = fig.add_subplot(gs[2, 1])  # Speed distribution
    ax5 = fig.add_subplot(gs[3, :])  # Pedestrian wait times
    
    # Data lists
    step_list = []
    speed_list = []
    density_list = []
    truck_count_list = []
    sport_count_list = []
    car_count_list = []
    pedestrian_wait_list = []
    pedestrian_crossed_list = []
    
    fig.suptitle('TRAFFIC SLOW SIMULATION - Real-Time Analysis', 
                 fontsize=16, fontweight='bold', color='black')
    
    def update_plot(frame):
        """Update plot for each frame."""
        # Run simulation step
        model.step()
        
        # Get statistics
        stats = model.get_statistics()
        
        # Count agent types
        regular_cars = sum(1 for a in model.schedule.agents if isinstance(a, CarAgent) and type(a) == CarAgent)
        trucks = sum(1 for a in model.schedule.agents if isinstance(a, TruckAgent))
        sports = sum(1 for a in model.schedule.agents if isinstance(a, SportCarAgent))
        pedestrians_waiting = sum(1 for a in model.schedule.agents if isinstance(a, PedestrianAgent) and not a.has_crossed and not a.is_crossing)
        pedestrians_crossing = sum(1 for a in model.schedule.agents if isinstance(a, PedestrianAgent) and a.is_crossing)
        
        # Collect data
        step_list.append(len(step_list))
        speed_list.append(stats['average_speed'])
        density_list.append(stats['density'])
        truck_count_list.append(trucks)
        sport_count_list.append(sports)
        car_count_list.append(regular_cars)
        
        # Average pedestrian wait time
        avg_ped_wait = statistics.mean(model.pedestrian_wait_times) if model.pedestrian_wait_times else 0
        pedestrian_wait_list.append(avg_ped_wait)
        pedestrian_crossed_list.append(model.pedestrian_crossing_count)
        
        # Clear axes
        ax1.clear()
        ax2.clear()
        ax3.clear()
        ax4.clear()
        ax5.clear()
        
        # ===== PLOT 1: Road Visualization =====
        ax1.set_xlim(-2, road_length + 2)
        ax1.set_ylim(-1, 2)
        ax1.set_facecolor('white')
        
        # Draw road
        road_rect = Rectangle((-1, 0.2), road_length + 2, 0.6, 
                             facecolor='#EEEEEE', edgecolor='#333333', linewidth=2)
        ax1.add_patch(road_rect)
        
        # Draw road markings
        for i in range(0, road_length, 10):
            ax1.plot([i, i], [0.2, 0.25], 'k-', linewidth=1, alpha=0.3)
        
        # Plot agents
        for agent in model.schedule.agents:
            color, marker = get_agent_color(agent)
            road_pos = agent.road_pos if hasattr(agent, 'road_pos') else agent.pos
            
            if isinstance(agent, PedestrianAgent):
                size = 100
                ax1.scatter(road_pos, 0.5, c=[color], s=size, marker=marker, 
                           alpha=0.9, edgecolor='black', linewidth=1.5, zorder=4)
            else:
                size = 200 if isinstance(agent, TruckAgent) else 150
                
                if isinstance(agent, TrafficLight):
                    ax1.scatter(road_pos, 0.5, c=[color], s=300, marker=marker, 
                               edgecolor='black', linewidth=2, zorder=5)
                else:
                    ax1.scatter(road_pos, 0.5, c=[color], s=size, marker=marker, 
                               alpha=0.8, edgecolor='black', linewidth=1, zorder=3)
        
        # Get car speeds for visualization
        car_positions = [a.road_pos for a in model.schedule.agents if isinstance(a, CarAgent)]
        car_speeds = [a.current_speed for a in model.schedule.agents if isinstance(a, CarAgent)]
        
        ax1.set_xlabel('Road Position', fontsize=10, color='black')
        ax1.set_title(f'Traffic Road (Step {len(step_list)})', fontsize=12, color='black', fontweight='bold')
        ax1.set_yticks([])
        ax1.set_facecolor('white')
        ax1.grid(True, alpha=0.2, axis='x', color='gray')
        
        # ===== PLOT 2: Statistics Over Time =====
        ax2.plot(step_list, speed_list, 'b-', label='Avg Speed', linewidth=2.5, marker='o', markersize=3)
        ax2_twin = ax2.twinx()
        ax2_twin.plot(step_list, density_list, 'r-', label='Density', linewidth=2.5, marker='s', markersize=3)
        
        ax2.set_xlabel('Step', fontsize=10, color='black')
        ax2.set_ylabel('Average Speed (cells/step)', color='blue', fontsize=10)
        ax2_twin.set_ylabel('Density (cars/cell)', color='red', fontsize=10)
        ax2.set_title('Traffic Metrics Over Time', fontsize=12, color='black', fontweight='bold')
        ax2.tick_params(axis='y', labelcolor='blue')
        ax2_twin.tick_params(axis='y', labelcolor='red')
        ax2.grid(True, alpha=0.2, color='gray')
        ax2.set_facecolor('white')
        
        lines1, labels1 = ax2.get_legend_handles_labels()
        lines2, labels2 = ax2_twin.get_legend_handles_labels()
        ax2.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9)
        
        # ===== PLOT 3: Agent Type Distribution =====
        agent_types = ['Regular', 'Trucks', 'Sports']
        counts = [regular_cars, trucks, sports]
        colors = ['#00AA00', '#0066FF', '#FF6600']
        
        bars = ax3.bar(agent_types, counts, color=colors, edgecolor='black', linewidth=2, alpha=0.8)
        ax3.set_ylabel('Count', fontsize=10, color='black')
        ax3.set_title('Vehicle Types', fontsize=12, color='black', fontweight='bold')
        ax3.set_facecolor('white')
        ax3.grid(True, alpha=0.2, axis='y', color='gray')
        
        # Add value labels on bars
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', color='black', fontsize=9)
        
        # ===== PLOT 4: Speed Distribution =====
        if car_speeds:
            ax4.hist(car_speeds, bins=10, color='#00FFFF', edgecolor='black', 
                    linewidth=1.5, alpha=0.7)
            ax4.axvline(np.mean(car_speeds), color='red', linestyle='--', 
                       linewidth=2, label=f'Mean: {np.mean(car_speeds):.2f}')
            ax4.set_xlabel('Speed (cells/step)', fontsize=10, color='black')
            ax4.set_ylabel('Frequency', fontsize=10, color='black')
            ax4.set_title('Speed Distribution', fontsize=12, color='black', fontweight='bold')
            ax4.legend(fontsize=9, loc='upper right')
        
        ax4.set_facecolor('white')
        ax4.grid(True, alpha=0.2, axis='y', color='gray')
        
        # ===== PLOT 5: Pedestrian Wait Times =====
        ax5.plot(step_list, pedestrian_wait_list, 'purple', label='Avg Pedestrian Wait Time', 
                linewidth=2.5, marker='o', markersize=3)
        ax5_twin = ax5.twinx()
        ax5_twin.plot(step_list, pedestrian_crossed_list, '#00FFFF', label='Pedestrians Crossed', 
                     linewidth=2.5, marker='s', markersize=3)
        
        ax5.set_xlabel('Step', fontsize=10, color='black')
        ax5.set_ylabel('Avg Wait Time (steps)', color='purple', fontsize=10)
        ax5_twin.set_ylabel('Crossings Completed', color='#0066FF', fontsize=10)
        ax5.set_title('Pedestrian Crossing Analysis', fontsize=12, color='black', fontweight='bold')
        ax5.tick_params(axis='y', labelcolor='purple')
        ax5_twin.tick_params(axis='y', labelcolor='#0066FF')
        ax5.grid(True, alpha=0.2, color='gray')
        ax5.set_facecolor('white')
        
        lines_ped, labels_ped = ax5.get_legend_handles_labels()
        lines_ped_twin, labels_ped_twin = ax5_twin.get_legend_handles_labels()
        ax5.legend(lines_ped + lines_ped_twin, labels_ped + labels_ped_twin, 
                  loc='upper left', fontsize=9)
        
        # Add legend for colors
        legend_elements = [
            Line2D([0], [0], marker='o', color='#00AA00', label='Regular Car', 
                  linestyle='', markersize=8, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='s', color='#0066FF', label='Truck', 
                  linestyle='', markersize=8, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='o', color='#FF6600', label='Sport Car', 
                  linestyle='', markersize=8, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='X', color='#00AA00', label='Green Light', 
                  linestyle='', markersize=10, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='X', color='#FFAA00', label='Yellow Light', 
                  linestyle='', markersize=10, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='X', color='#FF0000', label='Red Light', 
                  linestyle='', markersize=10, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='v', color='#AA00FF', label='Pedestrian Waiting', 
                  linestyle='', markersize=8, markeredgecolor='black', markeredgewidth=1),
            Line2D([0], [0], marker='^', color='#00FFFF', label='Pedestrian Crossing', 
                  linestyle='', markersize=8, markeredgecolor='black', markeredgewidth=1),
        ]
        fig.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.01),
                  ncol=8, fontsize=8, framealpha=0.95, fancybox=True, shadow=True,
                  facecolor='white', edgecolor='black')
        
        fig.tight_layout()
    
    # Create animation
    anim = animation.FuncAnimation(fig, update_plot, frames=steps, repeat=True, repeat_delay=2000, interval=50)
    
    plt.show()


def run_server(steps=300, road_length=100, car_count=30):
    """
    Run the visualization server.
    
    Args:
        steps: Number of simulation steps
        road_length: Length of the road
        car_count: Number of cars
    """
    visualize_simulation(steps=steps, road_length=road_length, car_count=car_count)
