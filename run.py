"""
Entry point for the Traffic Flow Simulation.
"""

import sys
from server import run_server


def main():
    """
    Main function to launch the Traffic Flow Simulation.
    """
    print("=" * 70)
    print("🚗 TRAFFIC FLOW SIMULATION (Enhanced Edition) 🚓".center(70))
    print("=" * 70)
    print("\n📊 Starting beautiful traffic simulation...\n")
    print("Features:")
    print("  • Multiple vehicle types (cars, trucks, sport cars)")
    print("  • Dynamic traffic lights (green → yellow → red)")
    print("  • Pedestrian agents with crossing behavior")
    print("  • Wait time tracking for cars and pedestrians")
    print("  • Live analytics dashboard")
    print("  • Real-time speed and density tracking")
    print("  • Pedestrian crossing statistics")
    print("\n⏯️  The simulation will start in a new window.")
    print("⏹️  Close the window to stop the simulation.\n")
    print("=" * 70 + "\n")
    
    try:
        # Run with 300 steps, road_length=100, car_count=30
        run_server(steps=300, road_length=100, car_count=30)
    except KeyboardInterrupt:
        print("\n\n🛑 Simulation stopped.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
