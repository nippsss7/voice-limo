#!/usr/bin/env python3

import math
import rospy
from sensor_msgs.msg import LaserScan


def scan_callback(msg):
    ranges = msg.ranges

    valid = []
    for i, r in enumerate(ranges):
        if not math.isinf(r) and not math.isnan(r) and r > 0.0:
            valid.append((i, r))

    if not valid:
        return

    nearest_idx, nearest_dist = min(valid, key=lambda x: x[1])

    rospy.loginfo_throttle(
        0.5,
        "Nearest obstacle at index=%d distance=%.2f total_points=%d",
        nearest_idx,
        nearest_dist,
        len(ranges)
    )


def main():
    rospy.init_node("lidar_front_finder")
    rospy.Subscriber("/scan", LaserScan, scan_callback)
    rospy.spin()


if __name__ == "__main__":
    main()
