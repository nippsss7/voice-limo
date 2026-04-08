#!/usr/bin/env python3

import math
import rospy
from sensor_msgs.msg import LaserScan


def scan_callback(msg):
    ranges = msg.ranges
    total_points = len(ranges)

    if total_points == 0:
        return

    window = 20

    front = list(ranges[:window]) + list(ranges[-window:])

    quarter = total_points // 4

    left = ranges[max(0, quarter - window): min(total_points, quarter + window)]

    right_center = 3 * quarter
    right = ranges[max(0, right_center - window): min(total_points, right_center + window)]

    def valid_min(values):
        vals = [v for v in values if not math.isinf(v) and not math.isnan(v) and v > 0.0]
        return min(vals) if vals else float("inf")

    front_min = valid_min(front)
    left_min = valid_min(left)
    right_min = valid_min(right)

    rospy.loginfo_throttle(
        1.0,
        "front=%.2f m | left=%.2f m | right=%.2f m | total_points=%d",
        front_min,
        left_min,
        right_min,
        total_points
    )


def main():
    rospy.init_node("lidar_debug")
    rospy.Subscriber("/scan", LaserScan, scan_callback)
    rospy.loginfo("LIDAR debug started.")
    rospy.spin()


if __name__ == "__main__":
    main()
