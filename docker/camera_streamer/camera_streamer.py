#!/usr/bin/env python3

import os
import sys
import time
from typing import Optional

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


class CameraStreamer(Node):
    """ROS 2画像をH.264 / RTP / UDPで配信するノード。"""

    def __init__(self) -> None:
        super().__init__("camera_streamer", namespace=os.getenv("ROS_NAMESPACE", ""))

        self.topic = os.getenv(
            "IMAGE_TOPIC",
            "/asv/camera/front/image",
        )
        self.udp_host = os.getenv(
            "UDP_HOST",
            "127.0.0.1",
        )
        self.udp_port = self._read_positive_int("UDP_PORT", 5600)

        self.width = self._read_positive_int("VIDEO_WIDTH", 1280)
        self.height = self._read_positive_int("VIDEO_HEIGHT", 720)
        self.fps = self._read_positive_float("VIDEO_FPS", 30.0)
        self.bitrate = self._read_positive_int(
            "VIDEO_BITRATE_KBPS",
            4000,
        )
        self.key_int_max = self._read_positive_int(
            "VIDEO_KEY_INT_MAX",
            max(1, round(self.fps)),
        )

        self.bridge = CvBridge()
        self.writer = self._create_writer()

        self.frame_count = 0
        self.first_frame_received = False
        self.start_monotonic: Optional[float] = None
        self.last_status_monotonic = time.monotonic()
        self.last_error_monotonic = 0.0

        # センサ画像向けQoS。
        # 古い画像を溜めず、最新フレームを優先する。
        self.subscription = self.create_subscription(
            Image,
            self.topic,
            self.image_callback,
            qos_profile_sensor_data,
        )

        self.status_timer = self.create_timer(
            5.0,
            self.report_status,
        )

        self.get_logger().info(
            f"Subscribing to {self.topic}"
        )
        self.get_logger().info(
            f"Streaming H.264/RTP to "
            f"{self.udp_host}:{self.udp_port}"
        )

    @staticmethod
    def _read_positive_int(name: str, default: int) -> int:
        raw = os.getenv(name, str(default))

        try:
            value = int(raw)
        except ValueError as exc:
            raise ValueError(
                f"{name} must be an integer: {raw!r}"
            ) from exc

        if value <= 0:
            raise ValueError(
                f"{name} must be positive: {value}"
            )

        return value

    @staticmethod
    def _read_positive_float(
        name: str,
        default: float,
    ) -> float:
        raw = os.getenv(name, str(default))

        try:
            value = float(raw)
        except ValueError as exc:
            raise ValueError(
                f"{name} must be numeric: {raw!r}"
            ) from exc

        if value <= 0.0:
            raise ValueError(
                f"{name} must be positive: {value}"
            )

        return value

    def _create_writer(self) -> cv2.VideoWriter:
        fps_integer = max(1, round(self.fps))

        pipeline = (
            "appsrc is-live=true block=false format=time "
            f"caps=video/x-raw,format=BGR,"
            f"width={self.width},"
            f"height={self.height},"
            f"framerate={fps_integer}/1 "
            "! queue leaky=downstream max-size-buffers=2 "
            "! videoconvert "
            "! video/x-raw,format=I420 "
            "! x264enc "
            "tune=zerolatency "
            "speed-preset=ultrafast "
            f"bitrate={self.bitrate} "
            f"key-int-max={self.key_int_max} "
            "byte-stream=true "
            "! h264parse "
            "! rtph264pay config-interval=1 pt=96 "
            f"! udpsink host={self.udp_host} "
            f"port={self.udp_port} "
            "sync=false async=false"
        )

        self.get_logger().info(
            f"GStreamer pipeline: {pipeline}"
        )

        writer = cv2.VideoWriter(
            pipeline,
            cv2.CAP_GSTREAMER,
            0,
            self.fps,
            (self.width, self.height),
            True,
        )

        if not writer.isOpened():
            raise RuntimeError(
                "Failed to open GStreamer VideoWriter pipeline"
            )

        return writer

    def image_callback(self, msg: Image) -> None:
        try:
            frame = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding="bgr8",
            )

            if frame is None or frame.size == 0:
                raise RuntimeError("Received an empty image")

            source_height, source_width = frame.shape[:2]

            if not self.first_frame_received:
                self.first_frame_received = True
                self.start_monotonic = time.monotonic()

                self.get_logger().info(
                    "First image received: "
                    f"{source_width}x{source_height}, "
                    f"encoding={msg.encoding}"
                )

            if (
                source_width != self.width
                or source_height != self.height
            ):
                frame = cv2.resize(
                    frame,
                    (self.width, self.height),
                    interpolation=cv2.INTER_LINEAR,
                )

            if not self.writer.isOpened():
                raise RuntimeError(
                    "GStreamer writer is no longer open"
                )

            # Python版VideoWriter.write()は正常時も戻り値を返さない。
            # 初回受信ログとUDP送信確認で動作を監視する。
            self.writer.write(frame)
            self.frame_count += 1

        except Exception as exc:
            # 毎フレーム同じエラーを大量出力しないよう1秒に1回まで。
            now = time.monotonic()

            if now - self.last_error_monotonic >= 1.0:
                self.get_logger().error(
                    f"Failed to process image: {exc}"
                )
                self.last_error_monotonic = now

    def report_status(self) -> None:
        now = time.monotonic()

        if not self.first_frame_received:
            self.get_logger().warning(
                f"Waiting for images on {self.topic}"
            )
            return

        if self.start_monotonic is None:
            return

        elapsed = now - self.start_monotonic

        if elapsed <= 0.0:
            return

        average_fps = self.frame_count / elapsed

        self.get_logger().info(
            "Streaming status: "
            f"frames={self.frame_count}, "
            f"average={average_fps:.1f} fps, "
            f"target={self.udp_host}:{self.udp_port}"
        )

        self.last_status_monotonic = now

    def destroy_node(self) -> bool:
        self.get_logger().info(
            "Stopping camera streamer..."
        )

        if self.writer.isOpened():
            self.writer.release()

        return super().destroy_node()


def main() -> None:
    rclpy.init()

    node: Optional[CameraStreamer] = None

    try:
        node = CameraStreamer()
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    except Exception as exc:
        print(
            f"[camera-streamer] fatal error: {exc}",
            file=sys.stderr,
        )
        raise

    finally:
        if node is not None:
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
