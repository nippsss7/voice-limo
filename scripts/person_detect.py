#!/usr/bin/env python3

import rospy
import cv2
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge


class PersonDetector:
    def __init__(self):
        self.bridge = CvBridge()

        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

        self.last_state = "none"
        self.last_publish_time = rospy.Time.now()

        self.voice_pub = rospy.Publisher("/voice_cmd", String, queue_size=10)

        rospy.Subscriber("/usb_cam/image_raw", Image, self.image_callback)

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except Exception as e:
            rospy.logerr("CV Bridge error: %s", str(e))
            return

        # Resize for faster detection
        frame = cv2.resize(frame, (640, 480))

        rects, weights = self.hog.detectMultiScale(
            frame,
            winStride=(8, 8),
            padding=(8, 8),
            scale=1.05
        )

        person_found = len(rects) > 0
        now = rospy.Time.now()

        if person_found:
            rospy.loginfo_throttle(1.0, "Person detected.")

            # Only send stop once every 3 seconds max
            if (now - self.last_publish_time).to_sec() > 3.0:
                self.voice_pub.publish(String(data="stop"))
                self.last_publish_time = now

            self.last_state = "person"
        else:
            rospy.loginfo_throttle(2.0, "No person detected.")
            self.last_state = "none"


def main():
    rospy.init_node("person_detector")
    PersonDetector()
    rospy.loginfo("Person detector started.")
    rospy.spin()


if __name__ == "__main__":
    main()
