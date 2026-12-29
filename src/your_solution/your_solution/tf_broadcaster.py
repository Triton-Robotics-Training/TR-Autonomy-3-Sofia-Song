import rclpy
from rclpy.node import Node

from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
from tr_messages.msg import DetWithImg, SimGroundTruth

class TfBroadcaster(Node):
    def __init__(self):
        super().__init__('tf_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.detection_sub = self.create_subscription(
            DetWithImg,
            '/detections',
            self.detection_callback,
            10
        )
        self.ground_truth_sub = self.create_subscription(
            SimGroundTruth,
            '/simulation/ground_truth',
            self.ground_truth_callback,
            10
        )

        self.get_logger().info('TF Broadcaster started!')

    def create_transform(self, parent_frame, child_frame, pose, stamp):
        """Convert a Pose into a TransformStamped message."""

        transform = TransformStamped()

        transform.header.stamp = stamp
        transform.header.frame_id = parent_frame
        transform.child_frame_id = child_frame

        transform.transform.translation.x = pose.position.x
        transform.transform.translation.y = pose.position.y
        transform.transform.translation.z = pose.position.z

        transform.transform.rotation.x = pose.orientation.x
        transform.transform.rotation.y = pose.orientation.y
        transform.transform.rotation.z = pose.orientation.z
        transform.transform.rotation.w = pose.orientation.w

        return transform

    def detection_callback(self, msg):
        # Get the detection information
        detections = msg.detection_info.detections

        if not detections:
            return
        if not detections[0].results:
            return

        # Get the 3D pose of the detected panel
        pose = detections[0].results[0].pose.pose

        # Create the transform
        transform = self.create_transform(
            'camera_frame',
            'detected_panel',
            pose,
            msg.detection_info.header.stamp
        )

        # Publish the transform
        self.broadcaster.sendTransform(transform)

    def ground_truth_callback(self, msg):
        stamp = msg.header.stamp

        # Primary robot camera pose
        camera_transform = self.create_transform(
            'map',
            'camera_frame',
            msg.primary_robot.camera_pose,
            stamp
        )

        transforms = [camera_transform]

        # Secondary robot armor panel poses
        for i, panel_pose in enumerate(msg.secondary_robot.armor_panel_poses):
            panel_transform = self.create_transform(
                'map',
                f'panel_{i}',
                panel_pose,
                stamp
            )
            transforms.append(panel_transform)

        self.broadcaster.sendTransform(transforms)


def main(args=None):
    rclpy.init(args=args)

    node = TfBroadcaster()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
