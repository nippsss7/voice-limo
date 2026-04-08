#!/usr/bin/env python3

import rospy
from geometry_msgs.msg import Twist
from explanation import set_reason


class RobotController:
    def __init__(self):
        self.pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
        self.current_linear_x = 0.0
        self.current_angular_z = 0.0

    def set_velocity(self, linear_x=0.0, angular_z=0.0):
        self.current_linear_x = linear_x
        self.current_angular_z = angular_z

    def publish_current_velocity(self):
        msg = Twist()
        msg.linear.x = self.current_linear_x
        msg.linear.y = 0.0
        msg.linear.z = 0.0
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = self.current_angular_z
        self.pub.publish(msg)

    def publish_zero(self, times=10):
        msg = Twist()
        rate = rospy.Rate(20)
        for _ in range(times):
            self.pub.publish(msg)
            rate.sleep()

    def straighten_wheels(self):
        # tiny straight command helps center steering
        self.set_velocity(0.05, 0.0)
        rate = rospy.Rate(20)
        for _ in range(6):
            self.publish_current_velocity()
            rate.sleep()
        self.set_velocity(0.0, 0.0)
        self.publish_zero(6)

    def stop_robot(self):
        self.set_velocity(0.0, 0.0)
        self.publish_zero(10)
        set_reason("I stopped because you gave the stop command.")

    def move_forward(self):
        self.set_velocity(0.15, 0.0)
        set_reason("I moved forward because you gave the forward command.")

    def move_backward(self):
        self.set_velocity(-0.15, 0.0)
        set_reason("I moved backward because you gave the backward command.")

    def turn_left(self):
        self.set_velocity(0.12, 0.8)
        set_reason("I turned left because you gave the left command.")

    def turn_right(self):
        self.set_velocity(0.12, -0.8)
        set_reason("I turned right because you gave the right command.")
