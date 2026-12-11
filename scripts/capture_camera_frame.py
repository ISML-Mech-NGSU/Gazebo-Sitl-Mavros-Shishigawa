import rclpy,cv2,time
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
rclpy.init();n=Node('single_asv_camera_snapshot');done=[]
def capture(m):
 cv2.imwrite('/tmp/asv_small_wave_camera.png',CvBridge().imgmsg_to_cv2(m,'bgr8'));done.append(True)
n.create_subscription(Image,'/asv1/camera/front/image',capture,qos_profile_sensor_data);deadline=time.monotonic()+10
while not done and time.monotonic()<deadline:rclpy.spin_once(n,timeout_sec=.5)
n.destroy_node();rclpy.shutdown();assert done,'No image within 10s'
