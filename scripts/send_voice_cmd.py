#!/usr/bin/env python3

import sys
import rospy
from std_msgs.msg import String


def main():
    rospy.init_node("send_voice_cmd_once", anonymous=True)

    # latch=True helps late subscribers receive the last message
    pub = rospy.Publisher("/voice_cmd", String, queue_size=10, latch=True)

    if len(sys.argv) < 2:
        print("Usage: send_voice_cmd.py <command>")
        return

    command = sys.argv[1]
    msg = String(data=command)

    print(f"Preparing to publish command: {command}")

    # Give ROS time to register the publisher
    rospy.sleep(1.0)

    rate = rospy.Rate(10)

    # Publish several times
    for i in range(20):
        pub.publish(msg)
        print(f"Published {i+1}/20: {command}")
        rate.sleep()

    # Keep node alive a little longer so message is delivered
    rospy.sleep(1.0)

    print("Done publishing.")


if __name__ == "__main__":
    main()
