# Restaurant Delivery Robot – Test Case Documentation

## TC1 – Normal Food Delivery to a Selected Table

### 1. Objective
To deliver food from the Kitchen to a selected customer table and return the robot to Home without requiring kitchen or customer confirmation.

### 2. Robot Behaviour

1. Robot starts at Home.
2. Robot navigates to the Kitchen.
3. Robot directly navigates to the selected customer table.
4. Robot completes the food delivery.
5. Robot returns to Home.

### 3. Algorithm

```text
START
  |
  v
Initialize ROS 2 Robot Node
  |
  v
Read Test Case and Target Table Parameters
  |
  v
Navigate to Kitchen
  |
  v
Select Customer Table
  |
  v
Navigate to Selected Table
  |
  v
Complete Food Delivery
  |
  v
Return to Home
  |
  v
END
```

### 4. Execution Commands

**Table 1**
```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=1 -p target_table:=table1
```

**Table 2**
```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=1 -p target_table:=table2
```

**Table 3**
```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=1 -p target_table:=table3
```

### 5. Expected Navigation

| Selected Table | Navigation Route |
|---|---|
| Table 1 | Home → Kitchen → Table 1 → Home |
| Table 2 | Home → Kitchen → Table 2 → Home |
| Table 3 | Home → Kitchen → Table 3 → Home |

### 6. Actual Test Result

- Table 1: Successful
- Table 2: Successful
- Table 3: Successful

**Final Status: PASSED**

All three delivery routes were successfully tested in the Gazebo simulation. Kitchen and customer confirmations were not required.



---

## TC2 – Waiting for Confirmation with Timeout

### 1. Objective
To verify that the robot waits for kitchen confirmation and automatically returns Home if confirmation is not received within the specified time.

### 2. Robot Behaviour

1. Robot starts at Home.
2. Robot navigates to the Kitchen.
3. Robot waits for kitchen confirmation for 10 seconds.
4. If no confirmation is received, the timer expires.
5. Robot automatically returns Home.

### 3. Algorithm

```text
START
  |
  v
Initialize ROS 2 Robot Node
  |
  v
Navigate to Kitchen
  |
  v
Wait for Kitchen Confirmation
  |
  v
Is Confirmation Received?
  |
  +---- YES ----> Continue Delivery
  |
  +---- NO -----> Wait Until Timeout
                       |
                       v
                  Return Home
                       |
                       v
                      END
```

### 4. Execution Command

```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=2
```

### 5. Timeout Configuration

- Confirmation topic: `/kitchen_confirmation`
- Message type: `std_msgs/msg/Bool`
- Timeout duration: 10 seconds

### 6. Expected Navigation

Home → Kitchen → Wait 10 seconds → Home

### 7. Actual Test Result

- Robot successfully reached the Kitchen.
- No kitchen confirmation was received.
- Timeout was triggered.
- Robot successfully returned Home.

**Final Status: PASSED**




## TC3 – Different Timeout Paths

### Objective
Verify that the robot follows different return paths depending on which confirmation times out.

### Scenario A – Kitchen Confirmation Timeout

Expected route:

Home → Kitchen → Home

Steps:
1. Start the restaurant simulation using the standard setup.
2. Run the robot:

```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=3
```

3. Allow the robot to reach the Kitchen.
4. Do not publish kitchen confirmation.
5. Wait for the 10-second timeout.

Expected result:
- Robot waits at the Kitchen.
- After timeout, robot directly returns Home.
- Robot stops at Home.

### Scenario B – Customer Confirmation Timeout

Expected route:

Home → Kitchen → Table 1 → Kitchen → Home

Steps:
1. Start the robot using the same command:

```bash
ros2 run restaurant_robot restaurant_robot_node --ros-args -p test_case:=3
```

2. Allow the robot to reach the Kitchen.
3. Publish kitchen confirmation from another terminal:

```bash
ros2 topic pub --once /kitchen_confirmation std_msgs/msg/Bool "{data: true}"
```

4. Allow the robot to reach Table 1.
5. Do not publish customer confirmation.
6. Wait for the 10-second timeout.

Expected result:
- Robot waits at Table 1.
- After timeout, robot returns to the Kitchen.
- After reaching the Kitchen, robot automatically returns Home.
- Robot stops at Home.

### Test Result

- Scenario A: PASSED
- Scenario B: PASSED


## TC4 – Order Cancellation

### Scenario A: Cancellation while travelling to Kitchen

**Execution:**
1. Start the robot from Home.
2. Robot starts navigating towards Kitchen.
3. Publish a cancellation message on `/cancel_order`.
4. Robot cancels its active navigation goal.
5. Robot returns directly to Home.

**Result:** PASS

### Scenario B: Cancellation while travelling to Customer Table

**Execution:**
1. Start the robot from Home.
2. Robot navigates to Kitchen.
3. Publish kitchen confirmation on `/kitchen_confirmation`.
4. Robot starts navigating towards Table 1.
5. Publish a cancellation message on `/cancel_order`.
6. Robot cancels its active navigation goal.
7. Robot returns to Kitchen.
8. Robot then returns to Home.

**Result:** PASS



## TC5 – Multiple Orders

### Objective
To deliver multiple customer orders to three different tables automatically.

### Execution
1. Robot starts from Home.
2. Robot navigates to Kitchen.
3. Robot collects all three customer orders.
4. Robot navigates to Table 1 and delivers food.
5. Robot navigates to Table 2 and delivers food.
6. Robot navigates to Table 3 and delivers food.
7. Robot returns to Home.

### Confirmation
- No kitchen confirmation required.
- No customer confirmation required.
- All three deliveries are performed automatically.

### Result
PASS – Robot successfully navigated from Home to Kitchen, delivered food to all three tables, and returned Home.



## Test Case 6 – Multiple Orders with Customer Confirmation and Timeout

### Objective
To verify that the restaurant delivery robot can handle multiple customer orders, wait for customer confirmation, skip unconfirmed orders after a timeout, and return to the Kitchen when at least one order is skipped.

### Robot Navigation Sequence
1. Robot starts at Home.
2. Robot navigates to the Kitchen.
3. Robot automatically proceeds to Table 1.
4. Robot waits for customer confirmation at each table.
5. If confirmation is received, the robot proceeds to the next table.
6. If confirmation is not received within 10 seconds, the order is skipped and the robot proceeds to the next table.
7. After visiting all three tables:
   - If all three customers confirm, the robot returns directly to Home.
   - If at least one customer does not confirm, the robot returns to the Kitchen first and then proceeds to Home.

### Customer Confirmation
The customer confirmation is received through the `/table_confirmation` topic.

Command:
```bash
ros2 topic pub --once /table_confirmation std_msgs/msg/Bool "{data: true}"
```

### Timeout Configuration
- Customer confirmation timeout: 10 seconds.
- If no confirmation is received within 10 seconds, the current order is skipped.

### Expected Results

**Scenario 1: All customers confirm**
- Table 1 – Confirmed.
- Table 2 – Confirmed.
- Table 3 – Confirmed.
- Final route: Table 3 → Home.

**Scenario 2: One customer does not confirm**
- Table 1 – Confirmed.
- Table 2 – Not confirmed.
- Table 3 – Confirmed.
- Final route: Table 3 → Kitchen → Home.

**Scenario 3: Multiple customers do not confirm**
- The robot skips each unconfirmed order after 10 seconds.
- The robot continues visiting the remaining tables.
- After Table 3, the robot returns to Kitchen and then Home.

### Actual Test Result
**PASS – Successfully Tested**

The robot successfully:
- Navigated from Home to Kitchen.
- Visited Table 1, Table 2, and

## TC7 – Dynamic Cancellation of Individual Table Orders

### 1. Objective
To implement a dynamic order cancellation system in which individual customer tables can cancel their food orders while the robot is travelling. The robot must skip cancelled tables and continue delivering orders to the remaining active tables.

### 2. Working Principle
1. Robot starts from Home.
2. Robot navigates to the Kitchen.
3. Robot collects the food orders.
4. Robot starts visiting Table 1, Table 2, and Table 3.
5. Individual tables can cancel their orders at any time while the robot is moving.
6. If the current destination cancels its order, the robot cancels its current navigation goal and redirects to the next active table.
7. If a future table cancels its order, the cancellation is recorded and that table is skipped when the robot selects its next destination.
8. After completing or skipping all table deliveries, the robot returns to the Kitchen and then Home.

### 3. ROS 2 Communication

**Topic Name:** `/table_order_cancellation`

**Message Type:** `std_msgs/msg/String`

**Supported Messages:**
- `table1` – Cancel Table 1 order.
- `table2` – Cancel Table 2 order.
- `table3` – Cancel Table 3 order.

### 4. Test Scenarios

**Scenario A – Current Table Cancellation**

- Robot starts from Home and reaches the Kitchen.
- Robot starts moving towards Table 1.
- Table 1 cancels its order while the robot is moving.
- Robot cancels navigation to Table 1.
- Robot skips Table 1 and redirects to Table 2.

**Expected Result:** Robot must skip Table 1 and continue towards Table 2.

**Actual Result:** Successfully tested. Robot cancelled its current navigation goal and redirected to Table 2.

**Status:** PASSED

---

**Scenario B – Future Table Cancellation**

- Robot moves towards Table 1.
- Table 1 cancels its order.
- Robot skips Table 1 and redirects to Table 2.
- While moving towards Table 2, Table 3 cancels its order.
- Robot completes the Table 2 delivery.
- Robot skips Table 3.
- Robot returns to Kitchen and then Home.

**Expected Result:** Robot must continue the active delivery and skip the cancelled future order.

**Actual Result:** Successfully tested. Robot completed Table 2 delivery, skipped Table 3, and returned to Home through the Kitchen.

**Status:** PASSED

---

**Scenario C – All Table Orders Cancelled**

- Robot starts from Home and reaches the Kitchen.
- Robot starts moving towards Table 1.
- Table 1 cancels its order.
- Table 2 cancels its order.
- Table 3 cancels its order.
- Robot skips all three tables.
- Robot returns to Kitchen and then Home.

**Expected Result:** Robot must not continue towards any cancelled table. It must return safely to Home through the Kitchen.

**Actual Result:** Successfully tested. Robot skipped all three cancelled orders and returned to Home through the Kitchen.

**Status:** PASSED

### 5. Implementation Features

- Individual cancellation of table orders.
- Dynamic navigation goal cancellation.
- Automatic redirection to the next active table.
- Tracking of cancelled table orders.
- Skipping cancelled future destinations.
- Support for cancelling one, two, or all three table orders.
- Automatic return to Kitchen and Home after completing or skipping deliveries.
- Independent implementation of TC7 without changing TC1–TC6 behaviour.

### 6. Final Result

TC7 was successfully implemented and tested using ROS 2 Humble and Nav2.

All three test scenarios were executed successfully. The robot dynamically handled individual order cancellations, skipped cancelled destinations, continued active deliveries, and returned to Home through the Kitchen.

**Final Status: PASSED**