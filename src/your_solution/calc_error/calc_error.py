import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.duration import Duration

from tf2_ros import Buffer, TransformListener, TransformException
from std_msgs.msg import Float64

class CalcError(Node):
    def __init__(self):
        super().__init__('calc_error')

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(
            self.tf_buffer,
            self
        )

        self.x_pub = self.create_publisher(
            Float64, 'x_err', 10
        )
        self.y_pub = self.create_publisher(
            Float64, 'y_err', 10
        )
        self.z_pub = self.create_publisher(
            Float64, 'z_err', 10
        )

        self.timer = self.create_timer(
            0.1,
            self.calculate_error
        )

        self.get_logger().info('Calculate Error node started!')
    def calculate_error(self):
        # Look slightly in the past to avoid future extrapolation.
        lookup_time = self.get_clock().now() - Duration(
            seconds=0.2
        )

        try:
            # Get detected panel position in the map frame.
            detected_transform = self.tf_buffer.lookup_transform(
                'map',
                'detected_panel',
                lookup_time,
                timeout=Duration(seconds=0.05)
            )

            detected = detected_transform.transform.translation

            # Store the closest panel's distance and position.
            closest_distance = float('inf')
            closest_position = None

            # Compare against all four ground-truth panels.
            for i in range(4):
                panel_transform = self.tf_buffer.lookup_transform(
                    'map',
                    f'panel_{i}',
                    lookup_time,
                    timeout=Duration(seconds=0.05)
                )

                panel = panel_transform.transform.translation

                dx = detected.x - panel.x
                dy = detected.y - panel.y
                dz = detected.z - panel.z

                distance = (
                    dx * dx + dy * dy + dz * dz
                ) ** 0.5

                if distance < closest_distance:
                    closest_distance = distance
                    closest_position = panel

            # Calculate signed positional errors.
            x_error = detected.x - closest_position.x
            y_error = detected.y - closest_position.y
            z_error = detected.z - closest_position.z

            # Publish the errors.
            x_msg = Float64()
            x_msg.data = x_error
            self.x_pub.publish(x_msg)

            y_msg = Float64()
            y_msg.data = y_error
            self.y_pub.publish(y_msg)

            z_msg = Float64()
            z_msg.data = z_error
            self.z_pub.publish(z_msg)

        except TransformException as ex:
            # For example, the detected panel may not exist yet.
            # Don't publish anything when a lookup fails.
            self.get_logger().debug(
                f'Could not calculate error: {ex}'
            )


def main(args=None):
    rclpy.init(args=args)

    node = CalcError()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()