#!/usr/bin/env python3

import rospy
from lidar_safety import LidarSafety


def main():
    rospy.init_node("lidar_test")
    safety = LidarSafety()

    rate = rospy.Rate(2)

    while not rospy.is_shutdown():
        rospy.loginfo(
            "Front safe: %s | Front min distance: %.2f m",
            safety.is_forward_safe(),
            safety.get_front_distance()
        )
        rate.sleep()


if __name__ == "__main__":
    main()
