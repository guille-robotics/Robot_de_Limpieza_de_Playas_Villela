#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from scipy.spatial.transform import Rotation as R
from sensor_msgs.msg import JointState

class OdomPublisherNode(Node):
    def __init__(self):
        super().__init__('odom_publisher_node')

        # Suscriptores
        self.create_subscription(Float32, 'x', self.x_callback, 10)
        self.create_subscription(Float32, 'y', self.y_callback, 10)
        self.create_subscription(Float32, 'phi', self.phi_callback, 10)
        self.create_subscription(Float32, 'uMeas', self.u_meas_callback, 10)
        self.create_subscription(Float32, 'wMeas', self.w_meas_callback, 10)
        self.create_subscription(Float32, 'wMeas_derecho', self.w_meas_right_callback, 10)
        self.create_subscription(Float32, 'wMeas_izquierdo', self.w_meas_left_callback, 10)

        # Publicadores
        self.odom_publisher = self.create_publisher(Odometry, '/odom', 10)
        self.joint_state_publisher = self.create_publisher(JointState, '/joint_states', 10)
        self.br_ = TransformBroadcaster(self)

        # Variables para almacenar los datos recibidos
        self.x = 0.0
        self.y = 0.0
        self.phi = 0.0
        self.u_meas = 0.0
        self.w_meas = 0.0
        self.w_meas_right = 0.0
        self.w_meas_left = 0.0

        # Timer para publicar odometría y estados de juntas
        self.create_timer(0.05, self.publish_odom_and_joint_states)

        # Timer para mostrar los valores recibidos
        self.create_timer(1.0, self.log_received_values)

    def x_callback(self, msg):
        self.x = msg.data

    def y_callback(self, msg):
        self.y = msg.data
        
    def phi_callback(self, msg):
        self.phi = msg.data
        
    def u_meas_callback(self, msg):
        self.u_meas = msg.data
    
    def w_meas_callback(self, msg):
        self.w_meas = msg.data
        
    def w_meas_right_callback(self, msg):
        self.w_meas_right = msg.data
        
    def w_meas_left_callback(self, msg):
        self.w_meas_left = msg.data
        
    def publish_odom_and_joint_states(self):
        # Publicar odometría
        odom_msg = Odometry()
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = "odom"
        odom_msg.child_frame_id = "base_footprint"

        odom_msg.pose.pose.position.x = self.x
        odom_msg.pose.pose.position.y = self.y
        
        q = R.from_euler('xyz', [0, 0, self.phi]).as_quat()
        odom_msg.pose.pose.orientation.x = q[0]
        odom_msg.pose.pose.orientation.y = q[1]
        odom_msg.pose.pose.orientation.z = q[2]
        odom_msg.pose.pose.orientation.w = q[3]

        odom_msg.twist.twist.linear.x = self.u_meas
        odom_msg.twist.twist.angular.z = self.w_meas

        self.odom_publisher.publish(odom_msg)

        transform_stamped_ = TransformStamped()
        transform_stamped_.header.frame_id = "odom"
        transform_stamped_.child_frame_id = "base_footprint"
        transform_stamped_.transform.translation.x = self.x
        transform_stamped_.transform.translation.y = self.y
        transform_stamped_.transform.translation.z = 0.0
        transform_stamped_.header.stamp = self.get_clock().now().to_msg()

        # Anadir la orientacion al transformado
        transform_stamped_.transform.rotation.x = q[0]
        transform_stamped_.transform.rotation.y = q[1]
        transform_stamped_.transform.rotation.z = q[2]
        transform_stamped_.transform.rotation.w = q[3]

        # Publicar el TF
        self.br_.sendTransform(transform_stamped_)

        # Publicar estados de juntas
        joint_state_msg = JointState()
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.name = ["left_wheel_joint", "right_wheel_joint"]
        joint_state_msg.position = [self.x, self.y]
        joint_state_msg.velocity = [self.w_meas_left, self.w_meas_right]

        self.joint_state_publisher.publish(joint_state_msg)

    def log_received_values(self):
        # Consolidar valores recibidos y mostrarlos
        self.get_logger().info(
            f"x: {self.x}, y: {self.y}, phi: {self.phi}, "
            f"uMeas: {self.u_meas},wMeas: {self.w_meas}, wMeas_derecho: {self.w_meas_right}, wMeas_izquierdo: {self.w_meas_left}"
        )

def main(args=None):
    rclpy.init(args=args)
    node = OdomPublisherNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
