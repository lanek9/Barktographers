#!/usr/bin/env python3

import rospy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist, Quaternion, Point
import tf
from tf.broadcaster import TransformBroadcaster

class FakeOdomPublisher(object):
    def __init__(self):
        rospy.init_node('fake_odom_publisher')
        self.odom_pub = rospy.Publisher('/odom', Odometry, queue_size=10)
        self.tf_broadcaster = TransformBroadcaster()
        rospy.Subscriber('/cmd_vel', Twist, self.cmd_vel_callback)

        self.rate = rospy.Rate(20)
        self.x = 0.0
        self.y = 0.0
        self.th = 0.0

    def cmd_vel_callback(self, msg):
        # Assuming a simple straight motion and rotation for demonstration
        linear_speed = msg.linear.x
        angular_speed = msg.angular.z

        # Update position
        self.x += linear_speed * 0.05  # Approximation
        self.y += 0  # Not moving sideways in this example
        self.th += angular_speed * 0.05  # Approximation

    def publish_odom(self):
        now = rospy.Time.now()
        quaternion = Quaternion(*tf.transformations.quaternion_from_euler(0, 0, self.th))

        # Publish transformation over tf
        self.tf_broadcaster.sendTransform((self.x, self.y, 0), (quaternion.x, quaternion.y, quaternion.z, quaternion.w), now, "base_link", "odom")

        # Publish Odometry message
        odom = Odometry()
        odom.header.stamp = now
        odom.header.frame_id = "odom"
        odom.pose.pose.position = Point(self.x, self.y, 0)
        odom.pose.pose.orientation = quaternion

        self.odom_pub.publish(odom)

    def run(self):
        while not rospy.is_shutdown():
            self.publish_odom()
            self.rate.sleep()

if __name__ == '__main__':
    fake_odom = FakeOdomPublisher()
    fake_odom.run()

