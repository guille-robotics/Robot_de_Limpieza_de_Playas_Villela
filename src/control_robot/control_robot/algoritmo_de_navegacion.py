#!/usr/bin/env python3
# ──────────────────────────────────────────────────────────────
#  Villela-Braitenberg  ROS 2 Humble  – v2025-05-30
#  • Navegación + evitación reactiva optimizada para robot 1×0.7 m
#  • Arco de evasión, detección de atasco y escalado de giro
# ──────────────────────────────────────────────────────────────
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from geometry_msgs.msg import Twist, Point, Vector3
from nav_msgs.msg      import Odometry
from sensor_msgs.msg   import LaserScan
from std_srvs.srv      import SetBool


class VillelaSimpleObstacleAvoidance(Node):
    # ──────────────────────────── INIT ────────────────────────────────
    def __init__(self):
        super().__init__('villela_simple_avoidance')

        # ╔════ 1. Parámetros generales ═══════════════════════════════╗
        self.Vmax   = 1.0
        self.Wmax   = math.pi / 2          # 90 °/s

        self.Kr_V_RL = 0.2                 # radio para V plena
        self.Kr_Prop = 0.25                # objetivo alcanzado

        # Robot ≈ 1.0 × 0.70 m  →  radio geométrico
        robot_radius = math.hypot(1.0, 0.70) / 2    # ≈ 0.60 m

        # Distancias de evitación (m)
        self.safe_dist = 0.90                         # antes: 1.0
        self.slow_zone = 0.70                         # freno suave inicia
        self.stop_dist = robot_radius + 0.10          # retroceso < 0.70 m

        # Evitación activa
        self.avoid_lin  = 0.12                        # avance en evasión
        self.avoid_ang0 = math.pi / 4                 # 45 °/s base

        # Control de giro
        self.Kp_w       = 2.0
        self.heading_ok = 0.15                        # rad

        # Contador de atasco
        self.stuck_counter = 0
        self.STUCK_LIMIT   = 30        # ≈ 3 s (10 Hz × 30)

        # ╔════ 2. Estado del nodo ════════════════════════════════════╗
        self.navigation_active = False
        self.paused            = False

        self.goal_x = self.goal_y = 0.0
        self.goal_reached       = False

        self.robot_x = self.robot_y = 0.0
        self.robot_theta        = 0.0
        self.laser_ranges       = []

        # ╔════ 3. ROS 2 I/O ══════════════════════════════════════════╗
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data)

        self.goal_sub = self.create_subscription(
            Point, '/goal_point', self.goal_callback, 10)

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.timer = self.create_timer(0.1, self.calculate_control)  # 10 Hz

        # Servicios
        self.create_service(SetBool, 'set_control_mode',
                            self.set_control_mode_callback)
        self.create_service(SetBool, 'set_paused',
                            self.set_paused_callback)

    # ─────────────────────────── Callbacks ────────────────────────────
    def odom_callback(self, msg):
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y
        _, _, self.robot_theta = self.quaternion_to_euler(
            msg.pose.pose.orientation.x,
            msg.pose.pose.orientation.y,
            msg.pose.pose.orientation.z,
            msg.pose.pose.orientation.w)

    def scan_callback(self, msg):
        # mantén solo valores finitos y recorta a 10 m
        self.laser_ranges = [min(r, 10.0) for r in msg.ranges if math.isfinite(r)]

    def goal_callback(self, msg):
        self.goal_x, self.goal_y = msg.x, msg.y
        self.goal_reached = False
        self.get_logger().info(f'🎯 Nuevo objetivo: ({msg.x:.2f}, {msg.y:.2f})')

    # ── Servicios ──
    def set_control_mode_callback(self, req, res):
        self.navigation_active = req.data
        res.success = True
        res.message = "Modo automático" if req.data else "Modo teleop"
        self.get_logger().info(res.message)
        return res

    def set_paused_callback(self, req, res):
        self.paused = req.data
        res.success = True
        res.message = "Robot pausado" if req.data else "Robot reanudado"
        self.get_logger().info(res.message)
        return res

    # ───────────────────── Control principal ─────────────────────────
    def calculate_control(self):
        if self.paused:
            self._publish_cmd(0.0, 0.0)
            return
        if not self.navigation_active:
            return

        min_dist = min(self.laser_ranges) if self.laser_ranges else 10.0

        # —— Geometría al objetivo ——
        dx, dy = self.goal_x - self.robot_x, self.goal_y - self.robot_y
        d      = math.hypot(dx, dy)
        alpha  = math.atan2(dy, dx)
        Oc     = math.atan2(math.sin(alpha - self.robot_theta),
                            math.cos(alpha - self.robot_theta))

        # —— Giro nominal ——
        w = self.Kp_w * Oc
        w = max(-self.Wmax, min(self.Wmax, w))
        if abs(Oc) < self.heading_ok:
            w = 0.0

        # —— Avance nominal ——
        v = self.Vmax if d > self.Kr_V_RL else d * (self.Vmax / self.Kr_V_RL)

        # —— Freno suave ——
        if min_dist < self.slow_zone:
            v *= max(0.0, (min_dist - self.stop_dist) /
                           (self.slow_zone - self.stop_dist))

        # —— Retroceso de emergencia ——
        if min_dist < self.stop_dist:
            v, w = -0.15, 0.0
            self.stuck_counter = 0           # resetea porque ya actuó fuerte
            self._publish_cmd(v, w)
            return

        # —— EVITACIÓN ACTIVA ———————————————————————————————
        if min_dist < self.safe_dist:
            # cuenta cuántos ciclos lleva “atascado”
            self.stuck_counter += 1
            # sector izquierdo / derecho
            mid        = len(self.laser_ranges) // 2
            left_min   = min(self.laser_ranges[:mid]) if mid else 10.0
            right_min  = min(self.laser_ranges[mid:]) if mid else 10.0
            turn_right = left_min < right_min     # True ⇒ gira derecha

            # velocidad angular base
            w = self.avoid_ang0 if turn_right else -self.avoid_ang0
            v = self.avoid_lin                    # avanza describiendo arco

            # Si lleva mucho rato, aumenta giro y cambia de lado
            if self.stuck_counter > self.STUCK_LIMIT:
                w = -math.copysign(self.Wmax, w)  # invierte y al máximo
                self.stuck_counter = 0            # reinicia contador

        else:
            self.stuck_counter = 0    # libre de obstáculo

        # —— Objetivo alcanzado ——
        if d < self.Kr_Prop:
            if not self.goal_reached:
                self.get_logger().info("✅ ¡Objetivo alcanzado!")
                self.goal_reached = True
            v = w = 0.0

        # —— Publicar comando ——
        self._publish_cmd(v, w)

    # ────────────────────── Utils ─────────────────────────────
    def _publish_cmd(self, v, w):
        self.cmd_vel_pub.publish(Twist(
            linear  = Vector3(x=v),
            angular = Vector3(z=w)
        ))

    @staticmethod
    def quaternion_to_euler(x, y, z, w):
        t0 = +2.0*(w*x + y*z)
        t1 = +1.0 - 2.0*(x*x + y*y)
        roll = math.atan2(t0, t1)

        t2 = +2.0*(w*y - z*x)
        t2 = +1.0 if t2 > +1.0 else (-1.0 if t2 < -1.0 else t2)
        pitch = math.asin(t2)

        t3 = +2.0*(w*z + x*y)
        t4 = +1.0 - 2.0*(y*y + z*z)
        yaw = math.atan2(t3, t4)
        return roll, pitch, yaw


# ──────────────────────────── main ───────────────────────────
def main(args=None):
    rclpy.init(args=args)
    node = VillelaSimpleObstacleAvoidance()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
