#!/usr/bin/env python3

import math
import rospy
from sensor_msgs.msg import LaserScan


class LidarSafety:
    def __init__(self):
        self.front_obstacle = False
        self.front_min_distance = float("inf")
        self.left_min_distance = float("inf")
        self.right_min_distance = float("inf")

        # Increase if robot stops too late
        self.safe_distance_threshold = 0.8

        # Based on your scan mapping:
        # left ≈ 3, front ≈ 180, right ≈ 335
        self.front_center_index = 180
        self.left_center_index = 3
        self.right_center_index = 335

        self.window_size = 20

        rospy.Subscriber("/scan", LaserScan, self.scan_callback)

    def get_valid_min(self, values):
        valid_ranges = [
            r for r in values
            if not math.isinf(r) and not math.isnan(r) and r > 0.0
        ]
        return min(valid_ranges) if valid_ranges else float("inf")

    def get_window(self, ranges, center, half_window):
        values = []
        total = len(ranges)

        for i in range(center - half_window, center + half_window + 1):
            values.append(ranges[i % total])

        return values

    def scan_callback(self, msg):
        ranges = msg.ranges

        if not ranges:
            return

        front_ranges = self.get_window(ranges, self.front_center_index, self.window_size)
        left_ranges = self.get_window(ranges, self.left_center_index, self.window_size)
        right_ranges = self.get_window(ranges, self.right_center_index, self.window_size)

        self.front_min_distance = self.get_valid_min(front_ranges)
        self.left_min_distance = self.get_valid_min(left_ranges)
        self.right_min_distance = self.get_valid_min(right_ranges)

        self.front_obstacle = self.front_min_distance < self.safe_distance_threshold

    def is_forward_safe(self):
        return not self.front_obstacle

    def get_front_distance(self):
        return self.front_min_distance

    def get_left_distance(self):
        return self.left_min_distance

    def get_right_distance(self):
        return self.right_min_distance

    def best_turn_direction(self):
        if self.left_min_distance > self.right_min_distance:
            return "left"
        return "right"
