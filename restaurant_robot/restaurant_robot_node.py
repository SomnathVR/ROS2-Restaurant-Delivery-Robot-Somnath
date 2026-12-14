
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import Bool, String

class RestaurantRobot(Node):

    def __init__(self):
        super().__init__('restaurant_robot_node')

        self.declare_parameter('test_case', 1)

        self.declare_parameter('target_table', 'table1')

        self.target_table = self.get_parameter(
            'target_table'
        ).value

        if self.target_table not in ['table1', 'table2', 'table3']:

            raise ValueError(
                'Invalid target_table! Choose table1, table2, or table3.'
            )


        self.test_case = self.get_parameter(
            'test_case'
        ).value

        self.get_logger().info(
            f'Running Test Case: {self.test_case}'
        )


        if self.test_case < 1 or self.test_case > 7:

            self.get_logger().error(
                'Invalid test case! Select a value between 1 and 7.'
            )

            raise ValueError('Invalid test case number')


        self.nav_client = ActionClient(
            self,
            NavigateToPose,
            '/navigate_to_pose'
        )

        self.active_goal_handle = None

        self.current_destination = 'kitchen'

        self.cancel_requested = False
        self.cancel_return_to_kitchen = False

        self.returning_to_kitchen = False

        # TC6: Track whether any customer order was skipped
        self.tc6_order_skipped = False

        # TC6: Track whether the robot is returning to Kitchen
        self.tc6_returning_to_kitchen = False

        # TC7: Track cancellation status of individual tables
        self.tc7_cancelled_tables = {
            'table1': False,
            'table2': False,
            'table3': False
        }

        # TC7: Track whether the robot is returning to Kitchen
        self.tc7_returning_to_kitchen = False

        # TC7: Track pending navigation redirection
        self.tc7_redirecting = False

         # TC7: Track the next table in the delivery sequence
        self.tc7_next_table_index = 0

         # TC7: Delivery route for customer tables
        self.tc7_table_route = [
            ('table1', 0.730, 2.486),
            ('table2', 0.949, 0.022),
            ('table3', 0.853, -2.586)
        ]

        self.kitchen_timer = None
        self.waiting_for_kitchen_confirmation = False


        self.table_timer = None
        self.waiting_for_table_confirmation = False

        self.kitchen_subscriber = self.create_subscription(
            Bool,
            '/kitchen_confirmation',
            self.kitchen_confirmation_callback,
            10
        )

        self.table_subscriber = self.create_subscription(
            Bool,
            '/table_confirmation',
            self.table_confirmation_callback,
            10
        )

        self.cancel_subscriber = self.create_subscription(
            Bool,
            '/cancel_order',
            self.cancel_order_callback,
            10
        )

        # TC7: Individual table order cancellation
        self.tc7_cancel_subscriber = self.create_subscription(
            String,
            '/table_order_cancellation',
            self.tc7_order_cancellation_callback,
            10
        )


        self.get_logger().info(
            'Restaurant Robot Node Started!'
        )


    def send_goal(self, x, y):
        self.get_logger().info(
            f'Sending navigation goal: x={x}, y={y}'
        )

        goal = NavigateToPose.Goal()

        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()

        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y

        goal.pose.pose.orientation.w = 1.0

        self.get_logger().info(
            'Waiting for Nav2 action server...'
        )

        server_ready = self.nav_client.wait_for_server(
            timeout_sec=5.0
        )

        if not server_ready:
            self.get_logger().error(
                'Nav2 action server is not available!'
            )
            return

        self.get_logger().info(
            'Nav2 action server is available!'
        )

        future = self.nav_client.send_goal_async(goal,feedback_callback=self.feedback_callback)

        future.add_done_callback(self.goal_response_callback)

    
    def go_to_target_table(self):

        if self.target_table == 'table1':

            self.current_destination = 'table1'
            self.send_goal(0.730, 2.486)

        elif self.target_table == 'table2':

            self.current_destination = 'table2'
            self.send_goal(0.949, 0.022)

        elif self.target_table == 'table3':

            self.current_destination = 'table3'
            self.send_goal(0.853, -2.586)

        else:

            self.get_logger().error(
                'Invalid target table! Select table1, table2, or table3.'
            )

    def goal_response_callback(self, future):

        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().info('Navigation Goal Rejected!')
            return

        self.get_logger().info('Navigation Goal Accepted!')

        # Store the active navigation goal handle
        self.active_goal_handle = goal_handle

        result_future = goal_handle.get_result_async()

        result_future.add_done_callback(self.get_result_callback)

    
    
    def get_result_callback(self, future):

        result = future.result()
        status = result.status

        if status == 4:

            self.get_logger().info('Navigation Succeeded!')

            if self.current_destination == 'kitchen':

                if self.test_case == 4 and self.cancel_return_to_kitchen:

                    self.get_logger().info(
                        'Robot returned to Kitchen after cancellation. Now returning Home.'
                    )

                    self.cancel_return_to_kitchen = False
                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 1:

                    self.get_logger().info(
                        'Kitchen reached. Moving to the selected customer table.'
                    )

                    self.go_to_target_table()

                elif self.test_case == 5:

                    self.get_logger().info(
                        'Kitchen reached. Moving to Table 1 for multiple orders.'
                    )

                    self.current_destination = 'table1'
                    self.send_goal(0.730, 2.486)

                elif self.test_case == 3 and self.returning_to_kitchen:

                    self.get_logger().info(
                        'Robot returned to Kitchen. Now returning Home.'
                    )

                    self.returning_to_kitchen = False
                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 6 and self.tc6_returning_to_kitchen:

                    self.get_logger().info(
                        'Robot returned to Kitchen after skipping an order. Now returning Home.'
                    )

                    self.tc6_returning_to_kitchen = False
                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 6:

                    self.get_logger().info(
                        'Kitchen reached. Starting multiple customer deliveries.'
                    )

                    self.current_destination = 'table1'
                    self.send_goal(0.730, 2.486)

                elif self.test_case == 7:

                    if self.tc7_returning_to_kitchen:

                        self.get_logger().info(
                            'TC7: Returned to Kitchen. Now returning Home.'
                        )

                        self.tc7_returning_to_kitchen = False
                        self.current_destination = 'home'
                        self.send_goal(-3.859, -3.647)

                    else:

                        self.get_logger().info(
                            'TC7: Kitchen reached. Starting dynamic table deliveries.'
                        )

                        self.tc7_next_table_index = 0
                        self.tc7_move_to_next_active_table()

                else:

                    self.start_kitchen_timer()

            elif self.current_destination == 'table1':

                if self.test_case == 1:

                    self.get_logger().info(
                        'Food delivered to Table 1. Returning Home.'
                    )

                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 5:

                    self.get_logger().info(
                        'Food delivered to Table 1. Moving to Table 2.'
                    )

                    self.move_to_next_table()

                elif self.test_case == 7:

                    self.get_logger().info(
                        'TC7: Delivery to Table 1 completed.'
                    )

                    self.tc7_next_table_index += 1
                    self.tc7_move_to_next_active_table()

                else:

                    self.get_logger().info(
                        'Robot reached Table 1. Waiting for customer confirmation.'
                    )

                    self.start_table_timer()

            elif self.current_destination == 'table2':

                if self.test_case == 1:

                    self.get_logger().info(
                        'Food delivered to Table 2. Returning Home.'
                    )

                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 5:

                    self.get_logger().info(
                        'Food delivered to Table 2. Moving to Table 3.'
                    )

                    self.move_to_next_table()

                elif self.test_case == 7:

                    self.get_logger().info(
                        'TC7: Delivery to Table 2 completed.'
                    )

                    self.tc7_next_table_index += 1
                    self.tc7_move_to_next_active_table()

                else:

                    self.get_logger().info(
                        'Robot reached Table 2. Waiting for customer confirmation.'
                    )

                    self.start_table_timer()

            elif self.current_destination == 'table3':

                if self.test_case == 1:

                    self.get_logger().info(
                        'Food delivered to Table 3. Returning Home.'
                    )

                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 5:

                    self.get_logger().info(
                        'Food delivered to Table 3. All orders completed. Returning Home.'
                    )

                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

                elif self.test_case == 7:

                    self.get_logger().info(
                        'TC7: Delivery to Table 3 completed.'
                    )

                    self.tc7_next_table_index += 1
                    self.tc7_move_to_next_active_table()

                else:

                    self.get_logger().info(
                        'Robot reached Table 3. Waiting for customer confirmation.'
                    )

                    self.start_table_timer()

            elif self.current_destination == 'home':

                self.get_logger().info(
                    'Restaurant delivery sequence completed!'
                )

        elif status == 5:

            self.get_logger().info('Navigation Canceled!')

            self.active_goal_handle = None

            if self.test_case == 7 and self.tc7_redirecting:

                self.get_logger().info(
                    'TC7: Navigation canceled. Redirecting to the next active table.'
                )

                self.tc7_redirecting = False
                self.tc7_move_to_next_active_table()

            elif self.cancel_requested:

                self.cancel_requested = False

                if self.cancel_return_to_kitchen:

                    self.get_logger().info(
                        'Cancellation confirmed. Returning to Kitchen.'
                    )

                    self.current_destination = 'kitchen'
                    self.send_goal(-2.445, 2.545)

                else:

                    self.get_logger().info(
                        'Cancellation confirmed. Returning directly Home.'
                    )

                    self.current_destination = 'home'
                    self.send_goal(-3.859, -3.647)

        else:

            self.get_logger().info(
                f'Navigation Failed! Status: {status}'
            )



    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback

        distance = feedback.distance_remaining

        self.get_logger().info(
            f'Distance remaining: {distance:.2f} meters'
        )


    def cancel_order_callback(self, msg):

        if not msg.data:
            return

        if self.test_case != 4:
            self.get_logger().warning(
                'Order cancellation is available only in Test Case 4.'
            )
            return

        if self.cancel_requested:
            return

        self.cancel_requested = True

        self.get_logger().warning(
            f'Order cancellation requested at {self.current_destination}!'
        )

        # Stop confirmation timers
        if self.kitchen_timer is not None:
            self.kitchen_timer.cancel()
            self.kitchen_timer = None

        if self.table_timer is not None:
            self.table_timer.cancel()
            self.table_timer = None

        self.waiting_for_kitchen_confirmation = False
        self.waiting_for_table_confirmation = False

        # Decide the return route
        if self.current_destination == 'kitchen':

            self.cancel_return_to_kitchen = False

        else:

            self.cancel_return_to_kitchen = True

        if self.active_goal_handle is not None:

            cancel_future = self.active_goal_handle.cancel_goal_async()

            cancel_future.add_done_callback(
                self.cancel_navigation_callback
            )

        else:

            self.get_logger().warning(
                'No active navigation goal to cancel.'
            )
    

    
    def cancel_navigation_callback(self, future):

        cancel_response = future.result()

        if cancel_response.goals_canceling:

            self.get_logger().info(
                'Nav2 accepted the cancellation request. Waiting for navigation to stop.'
            )

        else:

            self.get_logger().warning(
                'Nav2 did not accept the cancellation request.'
            )



    def kitchen_confirmation_callback(self, msg):

        if not self.waiting_for_kitchen_confirmation:
            return

        if msg.data:

            self.waiting_for_kitchen_confirmation = False

            if self.kitchen_timer is not None:
                self.kitchen_timer.cancel()
                self.kitchen_timer = None

            self.get_logger().info(
                'Kitchen confirmation received! Order is ready.'
            )

            self.current_destination = 'table1'
            self.send_goal(0.730, 2.486)

        else:
            self.get_logger().info(
                'Kitchen confirmation is not ready.'
            )
    
    

    def start_kitchen_timer(self):

        self.waiting_for_kitchen_confirmation = True

        self.get_logger().info(
            'Waiting for kitchen confirmation (10 seconds)...'
        )

        self.kitchen_timer = self.create_timer(
            10.0,
            self.kitchen_timeout_callback
        )


    def kitchen_timeout_callback(self):

        if not self.waiting_for_kitchen_confirmation:
            return

        self.waiting_for_kitchen_confirmation = False

        if self.kitchen_timer is not None:
            self.kitchen_timer.cancel()
            self.kitchen_timer = None

        self.get_logger().warning(
            'Kitchen confirmation timeout! Returning to Home.'
        )

        self.current_destination = 'home'
        self.send_goal(-3.859, -3.647)



    def start_table_timer(self):

        self.waiting_for_table_confirmation = True

        self.get_logger().info(
            'Waiting for customer confirmation (10 seconds)...'
        )

        self.table_timer = self.create_timer(
            10.0,
            self.table_timeout_callback
        )

    def table_timeout_callback(self):

        if not self.waiting_for_table_confirmation:
            return

        self.waiting_for_table_confirmation = False

        if self.table_timer is not None:
            self.table_timer.cancel()
            self.table_timer = None

        self.get_logger().warning(
            f'{self.current_destination} confirmation timeout!'
        )

        if self.test_case == 3:

            self.get_logger().warning(
                'Customer confirmation timeout! Returning to Kitchen.'
            )

            self.current_destination = 'kitchen'
            self.returning_to_kitchen = True
            self.send_goal(-2.445, 2.545)

        elif self.test_case == 6:

            self.get_logger().warning(
                f'{self.current_destination} order skipped due to no customer confirmation.'
            )

            self.tc6_order_skipped = True
            self.move_to_next_table()

        else:

            self.move_to_next_table()



    def move_to_next_table(self):

        if self.current_destination == 'table1':

            self.get_logger().info(
                'Moving to Customer Table 2.'
            )

            self.current_destination = 'table2'
            self.send_goal(0.949, 0.022)

        elif self.current_destination == 'table2':

            self.get_logger().info(
                'Moving to Customer Table 3.'
            )

            self.current_destination = 'table3'
            self.send_goal(0.853, -2.586)

        elif self.current_destination == 'table3':

            if self.test_case == 6 and self.tc6_order_skipped:

                self.get_logger().warning(
                    'At least one order was skipped. Returning to Kitchen before going Home.'
                )

                self.tc6_returning_to_kitchen = True
                self.current_destination = 'kitchen'
                self.send_goal(-2.445, 2.545)

            else:

                self.get_logger().info(
                    'All table deliveries completed. Returning Home.'
                )

                self.current_destination = 'home'
                self.send_goal(-3.859, -3.647)


    def tc7_move_to_next_active_table(self):

        while self.tc7_next_table_index < len(self.tc7_table_route):

            table_name, x, y = self.tc7_table_route[
                self.tc7_next_table_index
            ]

            if self.tc7_cancelled_tables[table_name]:

                self.get_logger().warning(
                    f'TC7: {table_name} order is cancelled. Skipping.'
                )

                self.tc7_next_table_index += 1
                continue

            self.get_logger().info(
                f'TC7: Moving to {table_name}.'
            )

            self.current_destination = table_name
            self.send_goal(x, y)
            return

        self.get_logger().info(
            'TC7: All remaining table deliveries completed or cancelled. Returning to Kitchen.'
        )

        self.tc7_returning_to_kitchen = True
        self.current_destination = 'kitchen'
        self.send_goal(-2.445, 2.545)



    def tc7_order_cancellation_callback(self, msg):

        if self.test_case != 7:
            return

        table_name = msg.data.strip().lower()

        if table_name not in self.tc7_cancelled_tables:

            self.get_logger().warning(
                f'TC7: Invalid table cancellation request: {table_name}'
            )
            return

        if self.tc7_cancelled_tables[table_name]:
            self.get_logger().info(
                f'TC7: {table_name} is already cancelled.'
            )
            return

        self.tc7_cancelled_tables[table_name] = True

        self.get_logger().warning(
            f'TC7: Cancellation received for {table_name}.'
        )

        if self.current_destination == table_name:

            if self.active_goal_handle is not None:

                if self.tc7_redirecting:
                    return

                self.tc7_redirecting = True

                self.get_logger().warning(
                    f'TC7: Cancelling navigation to {table_name} and redirecting.'
                )

                cancel_future = self.active_goal_handle.cancel_goal_async()

                cancel_future.add_done_callback(
                    self.tc7_cancel_response_callback
                )

    def tc7_cancel_response_callback(self, future):

        cancel_response = future.result()

        if cancel_response.goals_canceling:

            self.get_logger().info(
                'TC7: Nav2 accepted the navigation cancellation request.'
            )

        else:

            self.tc7_redirecting = False

            self.get_logger().warning(
                'TC7: Nav2 did not accept the cancellation request.'
            )



    def table_confirmation_callback(self, msg):

        if not self.waiting_for_table_confirmation:
            return

        if msg.data:

            self.waiting_for_table_confirmation = False

            if self.table_timer is not None:
                self.table_timer.cancel()
                self.table_timer = None

            self.get_logger().info(
                f'{self.current_destination} customer confirmation received!'
            )

            self.move_to_next_table()

        else:

            self.get_logger().info(
                'Customer is not ready. Continuing to wait.'
            )

def main(args=None):
    rclpy.init(args=args)

    node = RestaurantRobot()

    node.send_goal(-2.445, 2.545)   
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()