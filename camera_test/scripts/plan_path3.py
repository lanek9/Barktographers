#!/usr/bin/env python3

import rospy
import yaml
import numpy as np
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import PoseStamped, Pose, Point
from visualization_msgs.msg import Marker
from std_msgs.msg import String
from tf import TransformListener
from queue import PriorityQueue

room_pub = None

class PathPlanner:
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('path_planner', anonymous=True)
        self.room_pub = rospy.Publisher('target_room', String, queue_size=10)
        self.listener = TransformListener()
        


        # Load room coordinates from YAML file
        self.room_coords = self.load_room_coordinates("/home/lane/catkin_ws/src/Barktographers/camera_test/yaml/qr_coordinates.yaml")

        # Initialize the starting point and set the initial pose
        self.start_point = Pose()
        self.start_point.position.x, self.start_point.position.y, self.start_point.position.z = self.room_coords['start_point']
        self.start_point.orientation.w = 1.0
        self.initial_pose = self.start_point
        self.initial_pose_set = True

        # Initialize variables for map data and grid
        self.map_data = None
        self.grid = None

        # Subscribe to the map topic
        rospy.Subscriber('/map', OccupancyGrid, self.map_callback)
        
        # Initialize the path publisher
        self.path_publisher = rospy.Publisher('/path', Marker, queue_size=10)

    def handle_user_input(self):
        rate = rospy.Rate(10)  # 10 Hz
        while not rospy.is_shutdown():
            try:
                room_number_input = input("Enter the room number you wish to navigate to (or 'exit' to quit): ")
                if room_number_input.lower() == 'exit':
                    rospy.signal_shutdown('User requested exit.')
                else:
                    self.room_pub.publish(String(room_number_input))
                    rospy.loginfo(f"Published target room number: {room_number_input}")
            except Exception as e:
                rospy.logerr(f"Unexpected error in input thread: {e}")
            rate.sleep()

    # Load room coordinates from YAML file
    def load_room_coordinates(self, filepath):
        with open(filepath, 'r') as file:
            return yaml.safe_load(file)
  
    def goal_reached_callback(msg):
        rospy.loginfo("Goal destination reached.")
        reached_goal_pub.publish(String("goal_reached"))

    # Callback function for map data
    def map_callback(self, msg):
        rospy.loginfo("Received map data")
        self.map_data = msg
        self.grid = self.occupancy_grid_to_2d_array(msg)
        print("Grid shape:", self.grid.shape)
        rospy.loginfo(f"Grid Width: {msg.info.width}, Height: {msg.info.height}, Resolution: {msg.info.resolution} meters/cell")
        rospy.loginfo(f"Origin: {msg.info.origin.position.x}, {msg.info.origin.position.y}")

    # Convert world coordinates to grid coordinates
    def world_to_grid(self, position):
        x = int((position.x - self.map_data.info.origin.position.x) / self.map_data.info.resolution)
        y = int((position.y - self.map_data.info.origin.position.y) / self.map_data.info.resolution)
        if 0 <= x < self.grid.shape[1] and 0 <= y < self.grid.shape[0]:
            return (y, x)  # Adjusted to return (row, column)
        else:
            rospy.logerr(f"World coordinate x: {position.x}\ny: {position.y}\nz: {position.z} is out of grid bounds.")
            return None

    # Convert grid coordinates to world coordinates
    def grid_to_world(self, grid_point):
        x = grid_point[1] * self.map_data.info.resolution + self.map_data.info.origin.position.x
        y = grid_point[0] * self.map_data.info.resolution + self.map_data.info.origin.position.y
        return (x, y)

    # Convert occupancy grid to 2D array
    def occupancy_grid_to_2d_array(self, occupancy_grid):
        data = np.array(occupancy_grid.data)
        width, height = occupancy_grid.info.width, occupancy_grid.info.height
        grid = np.reshape(data, (height, width))

        # Occupied cells (100) are marked as 1, and everything else as 0
        grid[grid == 100] = 1  # Mark occupied (black) cells as 1
        grid[grid != 100] = 0  # Mark unoccupied (white) and unknown as 0

        return grid

    # A* search algorithm to find a path from start to goal
    def a_star_search(self, start, goal):
        def heuristic(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])

        frontier = PriorityQueue()
        frontier.put((0, start))  # Priority, Node
        came_from = {}
        cost_so_far = {}
        came_from[start] = None
        cost_so_far[start] = 0

        while not frontier.empty():
            current_priority, current = frontier.get()

            if current == goal:
                break

            for next in self.neighbors(current):
                new_cost = cost_so_far[current] + 1  # Assumes cost between neighbors is 1
                if next not in cost_so_far or new_cost < cost_so_far[next]:
                    cost_so_far[next] = new_cost
                    priority = new_cost + heuristic(goal, next)
                    frontier.put((priority, next))  # Update to include priority in put
                    came_from[next] = current

        # Check if a path was found
        if goal not in came_from:
            rospy.logerr("Goal not reachable from the start point.")
            return []

        # Reconstruct path only if goal was reached
        path = []
        current = goal
        while current != start:  # Ensure this loop does not execute if goal == start
            path.append(current)
            current = came_from.get(current, None)
            if current is None:  # Safety check to avoid infinite loop
                break
        path.append(start)  # optional
        path.reverse()  # optional
        return path

    # Get neighboring cells of a given cell
    def neighbors(self, current):
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        result = []
        for direction in directions:
            neighbor = (current[0] + direction[0], current[1] + direction[1])
            if 0 <= neighbor[0] < self.grid.shape[0] and 0 <= neighbor[1] < self.grid.shape[1]:
                if self.grid[neighbor[0]][neighbor[1]] == 0:
                    result.append(neighbor)
            else:
                rospy.logerr(f"Neighbor {neighbor} is out of bounds.")
        return result

    # Calculate path to a specific room
    def calculate_path_to_room(self, room_number):
        if room_number not in self.room_coords['rooms']:
            rospy.logwarn(f"Room {room_number} not found in coordinates.")
            return

        goal_coords = self.room_coords['rooms'][room_number]
        goal_pose = PoseStamped()
        goal_pose.header.frame_id = "map"
        goal_pose.header.stamp = rospy.Time.now()
        goal_pose.pose.position.x, goal_pose.pose.position.y, goal_pose.pose.position.z = goal_coords
        goal_pose.pose.orientation.w = 1.0  # Assuming facing towards the goal

        rospy.loginfo(f"Calculating path to room {room_number} at coordinates {goal_coords}.")

        # Convert start and goal positions to grid coordinates
        start_grid = self.world_to_grid(self.initial_pose.position)
        goal_grid = self.world_to_grid(goal_pose.pose.position)

        if start_grid is None or goal_grid is None:
            rospy.logerr("Start or goal position is out of grid bounds. Cannot proceed with pathfinding.")
            return

        # Use the A* algorithm to find a path
        path = self.a_star_search(start_grid, goal_grid)

        if path:
            # Convert the path back to world coordinates
            world_path = [self.grid_to_world(point) for point in path]
            # Publish the path
            self.publish_path(world_path)
            self.room_pub.publish(str(room_number))
        else:
            rospy.logwarn("No path found from the start to goal.")
            
        print("Start grid:", start_grid)
        print("Goal grid:", goal_grid)

    # Publish the calculated path
    def publish_path(self, path):
        marker = Marker()
        marker.header.frame_id = "map"
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD
        marker.scale.x = 0.05
        marker.color.a = 1.0
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.pose.orientation.w = 1.0
        for p in path:
            point = Point()
            point.x, point.y = p
            marker.points.append(point)
        self.path_publisher.publish(marker)
        rospy.loginfo("Path published.")

    # Run the path planner node
    def run(self):
        rospy.loginfo("Path planner node is running.")

        # Wait until map data is received
        while not self.map_data:
            rospy.loginfo("Waiting for map data...")
            rospy.sleep(1)  # Sleep for 1 second before checking again

        rospy.loginfo("Map data received.")

        rate = rospy.Rate(10)  # 10 Hz

        while not rospy.is_shutdown():
            # Prompt user for room number in terminal
            try:
                room_number_input = input("Enter the room number you wish to navigate to (or 'exit' to quit): ")
                if room_number_input.lower() == 'exit':
                    rospy.signal_shutdown('User requested exit.')
                else:
                    room_number = int(room_number_input)
                    self.calculate_path_to_room(room_number)
                    self.room_pub.publish(String(room_number_input))
                    #rospy.loginfo(f"Published target room number: {room_number_input}")
            except ValueError:
                rospy.logwarn("Invalid room number. Please enter a valid number.")
            except rospy.ROSInterruptException:
                break  # Ensure clean exit on ROS interrupt
            except Exception as e:
                rospy.logerr(f"Unexpected error: {e}")
            except KeyboardInterrupt:
                rospy.loginfo("Shutting down QR code scanner node.")  
              
                
            self.room_pub.publish(String(room_number_input))
            rospy.loginfo(f"Published target room number: {room_number_input}")
            rate.sleep()
            

if __name__ == '__main__':
    try:
        path_planner = PathPlanner()
        path_planner.run()
    except rospy.ROSInterruptException:
        pass
    except FileNotFoundError:
        rospy.logerr("Room coordinates YAML file not found.")
    except Exception as e:
        rospy.logerr(f"Unexpected error: {e}")

