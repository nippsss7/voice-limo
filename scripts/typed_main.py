#!/usr/bin/env python3

import rospy
from commands import FORWARD, BACKWARD, LEFT, RIGHT, STOP, EXPLAIN
from parser import parse_command
from explanation import get_reason, set_reason
from robot_controller import RobotController

obstacle_in_front = False


def main():
    global obstacle_in_front

    rospy.init_node("typed_limo_control")
    robot = RobotController()

    print("Typed LIMO control")
    print("Commands: forward, backward, left, right, stop, explain")
    print("Extra: obstacle on, obstacle off, quit")

    while not rospy.is_shutdown():
        user_input = input("Enter command: ").strip().lower()

        if user_input == "quit":
            robot.stop_robot()
            break

        elif user_input == "obstacle on":
            obstacle_in_front = True
            print("Obstacle simulation ON")

        elif user_input == "obstacle off":
            obstacle_in_front = False
            print("Obstacle simulation OFF")

        else:
            command = parse_command(user_input)

            if command == FORWARD:
                if not obstacle_in_front:
                    robot.move_forward()
                else:
                    print("Blocked.")
                    set_reason("I did not move forward because an obstacle is in front of me.")

            elif command == BACKWARD:
                robot.move_backward()

            elif command == LEFT:
                robot.turn_left()

            elif command == RIGHT:
                robot.turn_right()

            elif command == STOP:
                robot.stop_robot()

            elif command == EXPLAIN:
                print("Explanation:", get_reason())

            else:
                print("Unknown command.")

    robot.stop_robot()


if __name__ == "__main__":
    main()
