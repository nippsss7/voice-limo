#!/usr/bin/env python3

import rospy
from std_msgs.msg import String
from commands import FORWARD, BACKWARD, LEFT, RIGHT, STOP, EXPLAIN
from parser import parse_command
from explanation import get_reason, set_reason
from robot_controller import RobotController
from lidar_safety import LidarSafety

robot = None
lidar_safety = None

current_motion = "stop"
dodge_end_time = None
resume_forward_after_dodge = False


def command_callback(msg):
    global current_motion, dodge_end_time, resume_forward_after_dodge

    user_input = msg.data.strip().lower()
    command = parse_command(user_input)

    rospy.loginfo("Received command: %s", user_input)

    if command == FORWARD:
        distance = lidar_safety.get_front_distance()
        safe = lidar_safety.is_forward_safe()

        rospy.loginfo("FORWARD command | front=%.2f | safe=%s", distance, safe)

        if safe:
            robot.move_forward()
            current_motion = "forward"
            dodge_end_time = None
            resume_forward_after_dodge = False
            set_reason(
                f"I moved forward because the path ahead was clear. "
                f"The nearest object was {distance:.2f} meters away."
            )
        else:
            robot.stop_robot()
            current_motion = "stop"
            dodge_end_time = None
            resume_forward_after_dodge = False
            set_reason(
                f"I did not move forward because an obstacle is in front of me. "
                f"The nearest object is {distance:.2f} meters away."
            )

    elif command == BACKWARD:
        robot.move_backward()
        current_motion = "backward"
        dodge_end_time = None
        resume_forward_after_dodge = False
        set_reason("I moved backward because you gave the backward command.")

    elif command == LEFT:
        robot.turn_left()
        current_motion = "left"
        dodge_end_time = None
        resume_forward_after_dodge = False
        set_reason("I turned left because you gave the left command.")

    elif command == RIGHT:
        robot.turn_right()
        current_motion = "right"
        dodge_end_time = None
        resume_forward_after_dodge = False
        set_reason("I turned right because you gave the right command.")

    elif command == STOP:
        robot.stop_robot()
        current_motion = "stop"
        dodge_end_time = None
        resume_forward_after_dodge = False
        set_reason("I stopped because you gave the stop command.")

    elif command == EXPLAIN:
        rospy.loginfo("Explanation: %s", get_reason())

    else:
        rospy.loginfo("Unknown command.")


def start_dodge():
    global current_motion, dodge_end_time, resume_forward_after_dodge

    front_d = lidar_safety.get_front_distance()
    left_d = lidar_safety.get_left_distance()
    right_d = lidar_safety.get_right_distance()
    direction = lidar_safety.best_turn_direction()

    rospy.loginfo(
        "START_DODGE | front=%.2f | left=%.2f | right=%.2f | chosen=%s",
        front_d, left_d, right_d, direction
    )

    robot.stop_robot()

    if direction == "left":
        robot.turn_left()
        current_motion = "dodging_left"
        set_reason(
            f"I detected an obstacle ahead at {front_d:.2f} meters, so I turned left "
            f"because the left side had more space ({left_d:.2f} m) than the right side ({right_d:.2f} m)."
        )
    else:
        robot.turn_right()
        current_motion = "dodging_right"
        set_reason(
            f"I detected an obstacle ahead at {front_d:.2f} meters, so I turned right "
            f"because the right side had more space ({right_d:.2f} m) than the left side ({left_d:.2f} m)."
        )

    dodge_end_time = rospy.Time.now() + rospy.Duration(1.2)
    resume_forward_after_dodge = True


def main_loop():
    global current_motion, dodge_end_time, resume_forward_after_dodge

    rate = rospy.Rate(20)

    while not rospy.is_shutdown():
        front_d = lidar_safety.get_front_distance()
        left_d = lidar_safety.get_left_distance()
        right_d = lidar_safety.get_right_distance()
        safe = lidar_safety.is_forward_safe()

        rospy.loginfo_throttle(
            0.5,
            "LOOP | motion=%s | front=%.2f | left=%.2f | right=%.2f | safe=%s",
            current_motion, front_d, left_d, right_d, safe
        )

        if current_motion == "forward":
            if safe:
                robot.publish_current_velocity()
            else:
                rospy.loginfo("Obstacle detected while moving forward -> start_dodge()")
                start_dodge()

        elif current_motion in ["dodging_left", "dodging_right"]:
            robot.publish_current_velocity()

            if dodge_end_time is not None and rospy.Time.now() >= dodge_end_time:
                rospy.loginfo("Dodge turn complete.")
                robot.stop_robot()
                robot.straighten_wheels()
                dodge_end_time = None

                if resume_forward_after_dodge:
                    if lidar_safety.is_forward_safe():
                        rospy.loginfo("Path clear after dodge. Resuming forward.")
                        robot.move_forward()
                        current_motion = "forward"
                    else:
                        rospy.loginfo("Still blocked after dodge. Stopping.")
                        current_motion = "stop"
                        resume_forward_after_dodge = False

        elif current_motion in ["backward", "left", "right"]:
            robot.publish_current_velocity()

        else:
            robot.publish_current_velocity()

        rate.sleep()


def main():
    global robot, lidar_safety

    rospy.init_node("voice_limo_listener")
    robot = RobotController()
    lidar_safety = LidarSafety()

    rospy.Subscriber("/voice_cmd", String, command_callback)

    rospy.loginfo("Voice command listener with auto-turn obstacle avoidance started.")
    main_loop()


if __name__ == "__main__":
    main()
