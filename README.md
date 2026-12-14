
# Restaurant Delivery Robot Using ROS 2

## 1. Project Overview

The Restaurant Delivery Robot is a simulation-based project developed using ROS 2 Humble and Gazebo Classic.

The robot is designed to deliver orders from the kitchen to different customer tables and return to its home location.

The project includes robot navigation, order management, customer confirmation, cancellation handling, and multiple-order delivery.

## 2. Development Environment

- Operating System: Ubuntu 22.04 LTS
- ROS Version: ROS 2 Humble
- Simulation Tool: Gazebo Classic
- Programming Language: Python
- Robot Platform: TurtleBot3 Burger

## 3. Custom Restaurant Environment

A custom restaurant environment was created using an SDF (Simulation Description Format) world file.

The environment contains:
- One kitchen area.
- One robot Home station.
- Three customer tables.
- Floor and outer boundary walls.
- Partition walls separating different areas.

**World file location:**

`restaurant_robot/worlds/restaurant.world`

## 4. Steps to Create the Restaurant Environment

### Step 1: Create the worlds directory

```bash
mkdir -p ~/restaurant_robot_ws/src/restaurant_robot/worlds
```

### Step 2: Create the SDF world file

```bash
nano ~/restaurant_robot_ws/src/restaurant_robot/worlds/restaurant.world
```

### Step 3: Design the restaurant environment

The SDF file was used to define:
- Floor and outer walls.
- Partition walls.
- Kitchen counter.
- Robot Home station.
- Three customer tables.

### Step 4: Define object properties

Each object was configured with:

- `visual` – Defines the appearance of an object.
- `collision` – Defines the physical shape used for collision detection.
- `static` – Keeps an object fixed in the simulation.

### Step 5: Validate the world file

```bash
python3 -c 'import xml.etree.ElementTree as ET; ET.parse("worlds/restaurant.world"); print("World file syntax is valid")'
```

### Step 6: Configure the Gazebo model path

```bash
export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models
```

### Step 7: Launch the restaurant environment

```bash
gazebo ~/restaurant_robot_ws/src/restaurant_robot/worlds/restaurant.world
```

### Step 8: Verify the environment

The Gazebo environment was checked to confirm that the floor, walls, kitchen, Home station, and three customer tables were displayed correctly.





## 5. ROS 2 Python Package Creation

### Step 1: Create the ROS 2 package

A Python package was created inside the workspace using the `ament_python` build system.

```bash
cd ~/restaurant_robot_ws/src
ros2 pkg create restaurant_robot --build-type ament_python --dependencies rclpy
```

### Step 2: Create the Python node

A Python node named `restaurant_robot_node.py` was created inside the package.

**Node location:**

`restaurant_robot/restaurant_robot/restaurant_robot_node.py`

### Step 3: Implement the basic ROS 2 node

The node uses the `rclpy` library and the ROS 2 Node class.

Its initial implementation prints a startup message when executed.

### Step 4: Configure the executable

The `setup.py` file was configured with a console entry point:

```python
restaurant_robot_node = restaurant_robot.restaurant_robot_node:main
```

This allows the node to be launched using the ROS 2 run command.

### Step 5: Build the package

```bash
cd ~/restaurant_robot_ws
colcon build
```

### Step 6: Source the workspace

```bash
source install/setup.bash
```

### Step 7: Run the ROS 2 node

```bash
ros2 run restaurant_robot restaurant_robot_node
```

**Expected output:**

```text
[INFO] [restaurant_robot_node]: Restaurant Robot Node Started!
```

**Result:** The ROS 2 Python package was successfully created, built, and executed.




## 6. Restaurant Mapping Using SLAM Toolbox

### Objective
To create a 2D map of the custom restaurant environment using the TurtleBot3 Burger and SLAM Toolbox.

### Algorithm

1. Launch the custom restaurant environment in Gazebo.
2. Configure the TurtleBot3 Burger model.
3. Spawn the robot at the Home station.
4. Generate the robot URDF description using Xacro.
5. Start Robot State Publisher to publish robot link transformations (TF).
6. Launch SLAM Toolbox with simulation time enabled.
7. Open RViz2 and configure:
   - Fixed Frame: `map`
   - Map Topic: `/map`
   - LaserScan Topic: `/scan`
   - View: `TopDownOrtho`
8. Start keyboard teleoperation.
9. Move the robot slowly through the restaurant to scan walls, kitchen and customer tables.
10. Monitor the map in RViz2.
11. Save the completed map using the Nav2 map saver.

### Important Commands

**Generate robot description:**
```bash
xacro /opt/ros/humble/share/turtlebot3_description/urdf/turtlebot3_burger.urdf -o /tmp/turtlebot3_burger.urdf
```

**Start Robot State Publisher:**
```bash
ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(cat /tmp/turtlebot3_burger.urdf)" -p use_sim_time:=true
```

**Launch SLAM Toolbox:**
```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=True
```

**Start keyboard teleoperation:**
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Check generated map:**
```bash
ros2 topic echo /map --once
```

**Save restaurant map:**
```bash
ros2 run nav2_map_server map_saver_cli -f ~/restaurant_robot_ws/src/restaurant_robot/maps/restaurant_map
```

### Generated Map Files

- `maps/restaurant_map.pgm` – 2D occupancy map.
- `maps/restaurant_map.yaml` – Map metadata.

### Result

Successfully generated and saved a 2D occupancy map of the custom restaurant environment using TurtleBot3 Burger and SLAM Toolbox. The map resolution is 0.05 metres per pixel, with dimensions of 240 × 199 cells.

7. Autonomous Navigation Using Nav2
Objective:

To make the TurtleBot3 Burger navigate autonomously from Home to a selected destination inside the custom restaurant environment.

Algorithm:

Step 1: Launch the restaurant environment

Start the custom restaurant world in Gazebo.
ros2 launch gazebo_ros gazebo.launch.py \
world:=/home/robotic/restaurant_robot_ws/src/restaurant_robot/worlds/restaurant.world


Step 2: Spawn the TurtleBot3 robot

Configure the Burger model and spawn it at the Home location.
export TURTLEBOT3_MODEL=burger
export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models


Use spawn_entity.py to spawn the robot at coordinates (-4, -3.5).

Step 3: Start Robot State Publisher

Generate the robot description using Xacro and publish the robot's TF information.
xacro /opt/ros/humble/share/turtlebot3_description/urdf/turtlebot3_burger.urdf -o /tmp/turtlebot3_burger.urdf


Start the robot_state_publisher node using the generated URDF.

Step 4: Launch Nav2

Load the previously saved restaurant map and start the Navigation2 stack.
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
map:=/home/robotic/restaurant_robot_ws/src/restaurant_robot/maps/restaurant_map.yaml \
use_sim_time:=True


Step 5: Configure the initial robot position
- Open RViz2.
- Set the Fixed Frame to map.
- Select 2D Pose Estimate.
- Mark the robot's actual starting position at Home.
- Set its orientation.
AMCL uses this initial position to localize the robot on the map.

Step 6: Set the navigation goal
- Select Nav2 Goal in RViz2.
- Select the destination on the restaurant map.
- Set the desired orientation.
- Nav2 calculates a path to the destination.
Step 7: Perform autonomous navigation

Nav2 uses the global and local planners and the robot's sensor data to navigate towards the goal.

Step 8: Verify goal completion

Observe the robot in Gazebo and RViz2.

The robot successfully reaches the selected destination without manual keyboard control.

Result:

Successfully implemented and tested autonomous navigation using ROS 2 Navigation2 (Nav2) in the custom restaurant environment.


## 8. Autonomous Restaurant Delivery Using Python Action Client

### Objective
To develop a ROS 2 Python node that controls the TurtleBot3 Burger robot and autonomously navigates between the Home station, Kitchen, and three customer tables using the Nav2 Action Client.

### Algorithm

**Step 1: Create a Python Action Client**
- Import `ActionClient` from `rclpy.action`.
- Import `NavigateToPose` from `nav2_msgs.action`.
- Create an Action Client connected to `/navigate_to_pose`.

**Step 2: Define the destination coordinates**

The robot uses the following coordinates in the `map` frame:

| Destination | X | Y |
|---|---:|---:|
| Home | -3.859 | -3.647 |
| Kitchen | -2.445 | 2.545 |
| Table 1 | 0.730 | 2.486 |
| Table 2 | 0.949 | 0.022 |
| Table 3 | 0.853 | -2.586 |

**Step 3: Send the navigation goal**
- Create a `NavigateToPose.Goal()` object.
- Set the reference frame to `map`.
- Assign the destination coordinates.
- Send the goal using `send_goal_async()`.

**Step 4: Check goal acceptance**
- Use `goal_response_callback()`.
- Check whether Nav2 accepts the goal.
- If accepted, request the navigation result.

**Step 5: Monitor navigation feedback**
- Use `feedback_callback()`.
- Read `distance_remaining`.
- Display the remaining distance in the terminal.

**Step 6: Handle navigation results**
- Use `get_result_callback()`.
- Check whether navigation succeeded, failed, or was canceled.
- If successful, identify the current destination.

**Step 7: Perform sequential navigation**
- After reaching Kitchen, send the Table 1 goal.
- After reaching Table 1, send the Table 2 goal.
- After reaching Table 2, send the Table 3 goal.
- After reaching Table 3, send the Home goal.

**Step 8: Complete the delivery route**
- Robot reaches Home.
- Navigation stops after the final goal succeeds.

### Important Commands

Build the ROS 2 package:

```bash
cd ~/restaurant_robot_ws
colcon build
```

Source the workspace:

```bash
source /opt/ros/humble/setup.bash
source ~/restaurant_robot_ws/install/setup.bash
```

Run the restaurant robot node:

```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p use_sim_time:=true
```

### Python Methods Implemented

| Method | Purpose |
|---|---|
| `__init__()` | Initializes the ROS 2 node and Action Client |
| `send_goal()` | Sends navigation coordinates to Nav2 |
| `goal_response_callback()` | Checks goal acceptance |
| `feedback_callback()` | Displays remaining distance |
| `get_result_callback()` | Handles navigation results and sends the next goal |
| `main()` | Initializes and runs the ROS 2 node |

### Result

Successfully implemented and tested autonomous sequential navigation using a ROS 2 Python Action Client.

The TurtleBot3 Burger successfully completed the route:

**Home → Kitchen → Table 1 → Table 2 → Table 3 → Home**

The robot reached every destination autonomously and returned to the Home station without manually sending individual navigation goals.



## 9. Kitchen Confirmation and Timeout Handling

### Objective
Implement a kitchen confirmation mechanism using a ROS 2 Boolean topic. The robot waits for confirmation before starting customer deliveries.

### Algorithm

1. Robot navigates from Home to Kitchen.
2. After reaching Kitchen, start a 10-second timer.
3. Subscribe to `/kitchen_confirmation`.
4. If confirmation (`true`) is received:
   - Cancel the timer.
   - Navigate to Table 1.
   - Continue delivery to Table 2 and Table 3.
   - Return to Home.
5. If confirmation is not received within 10 seconds:
   - Trigger the timeout callback.
   - Cancel the timer.
   - Navigate directly back to Home.

### Important ROS 2 Commands

**Start the robot node:**
```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p use_sim_time:=true
```

**Send kitchen confirmation:**
```bash
ros2 topic pub --once /kitchen_confirmation std_msgs/msg/Bool "{data: true}"
```

**Send a negative confirmation:**
```bash
ros2 topic pub --once /kitchen_confirmation std_msgs/msg/Bool "{data: false}"
```

### ROS 2 Concepts Used

- Boolean message (`std_msgs/msg/Bool`)
- ROS 2 Topic Subscription
- Timer using `create_timer()`
- Timer cancellation using `cancel()`
- Callback functions
- Nav2 Action Client

### Testing Results

| Test Case | Result |
|---|---|
| Kitchen confirmation received | Successful |
| Kitchen confirmation timeout after 10 seconds | Successful |

## 10. Customer Table Confirmation and Timeout Handling

### Objective
Implement customer confirmation at each table using a ROS 2 Boolean topic. The robot waits for customer confirmation for 10 seconds before deciding whether to continue delivery or skip the table.

### Algorithm

1. Robot reaches Customer Table 1.
2. Start a 10-second timer.
3. Subscribe to `/table_confirmation`.
4. If confirmation (`true`) is received:
   - Cancel the timer.
   - Proceed to the next customer table.
5. If confirmation is not received within 10 seconds:
   - Trigger the timeout callback.
   - Cancel the timer.
   - Skip the current table.
   - Proceed to the next customer table.
6. Repeat the same process for Table 2 and Table 3.
7. After processing all three tables, return to Home.

### Important ROS 2 Commands

**Start the robot node:**
```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p use_sim_time:=true
```

**Send customer confirmation:**
```bash
ros2 topic pub --once /table_confirmation std_msgs/msg/Bool "{data: true}"
```

**Send negative confirmation:**
```bash
ros2 topic pub --once /table_confirmation std_msgs/msg/Bool "{data: false}"
```

### ROS 2 Concepts Used

- Boolean message (`std_msgs/msg/Bool`)
- ROS 2 Topic Subscription
- Timer using `create_timer()`
- Timer cancellation using `cancel()`
- Callback functions
- Conditional statements
- Nav2 Action Client

### Testing Results

| Test Case | Result |
|---|---|
| Table 1 confirmation received | Successful |
| Table 2 confirmation timeout | Successful |
| Table 3 confirmation received | Successful |
| Robot returned to Home | Successful |

### Verified Navigation Sequence

Home → Kitchen → Table 1 → Table 2 → Table 3 → Home

The robot successfully skipped Table 2 when no customer confirmation was received within 10 seconds and continued delivery to Table 3.

# ROS2-Restaurant-Delivery-Robot-Somnath

