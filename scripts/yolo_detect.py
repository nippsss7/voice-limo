#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from std_msgs.msg import String
from ultralytics import YOLO
import cv2
import subprocess


class YoloDetector:
    def __init__(self):
        self.bridge = CvBridge()
        self.model = YOLO("yolov8n.pt")

        self.voice_pub = rospy.Publisher("/voice_cmd", String, queue_size=10)

        self.last_spoken_label = ""
        self.last_speak_time = rospy.Time.now()
        self.speak_interval = 3.0
        self.is_speaking = False

        self.priority_order = [
            "person",
            "bottle",
            "chair",
            "cell phone",
            "laptop",
            "book"
        ]

        rospy.Subscriber("/usb_cam/image_raw", Image, self.image_callback)

    def choose_priority_label(self, labels):
        for item in self.priority_order:
            if item in labels:
                return item
        return sorted(labels)[0] if labels else None

    def speak(self, text):
        if self.is_speaking:
            return

        self.is_speaking = True
        try:
            process = subprocess.Popen(["espeak", text])
            process.wait()
        except Exception as e:
            rospy.logerr("Speech error: %s", str(e))
        finally:
            self.is_speaking = False

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except Exception as e:
            rospy.logerr("CV Bridge error: %s", str(e))
            return

        frame = cv2.resize(frame, (640, 480))
        results = self.model(frame, verbose=False)

        detected_labels = []

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                label = self.model.names[cls_id]

                if conf >= 0.5:
                    detected_labels.append(label)

        if not detected_labels:
            rospy.loginfo_throttle(2.0, "No objects detected.")
            return

        unique_labels = sorted(set(detected_labels))
        rospy.loginfo_throttle(1.0, "Detected: %s", ", ".join(unique_labels))

        chosen_label = self.choose_priority_label(unique_labels)
        now = rospy.Time.now()

        should_speak = False

        if chosen_label != self.last_spoken_label:
            should_speak = True
        elif (now - self.last_speak_time).to_sec() >= self.speak_interval:
            should_speak = True

        if should_speak and chosen_label is not None:
            speech = f"I detected {chosen_label}"
            rospy.loginfo("Speaking: %s", speech)
            self.speak(speech)
            self.last_spoken_label = chosen_label
            self.last_speak_time = rospy.Time.now()

        # Optional: stop only for person
        if "person" in unique_labels:
            if (now - self.last_speak_time).to_sec() > 2.0:
                self.voice_pub.publish(String(data="stop"))


def main():
    rospy.init_node("yolo_detector")
    YoloDetector()
    rospy.loginfo("YOLO detector with controlled speech started.")
    rospy.spin()


if __name__ == "__main__":
    main()
