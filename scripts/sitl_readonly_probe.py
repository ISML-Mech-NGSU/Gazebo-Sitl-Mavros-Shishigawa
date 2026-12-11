import json,time
from pymavlink import mavutil
c=mavutil.mavlink_connection('tcp:127.0.0.1:5762',source_system=254)
h=c.wait_heartbeat(timeout=12)
if h is None:raise RuntimeError('No heartbeat on diagnostic TCP 5762')
out={'SYSID':h.get_srcSystem(),'vehicle_type':h.type,'mode':mavutil.mode_string_v10(h),'heartbeat':h.to_dict(),'parameters':{}}
for name in ['MAV_SYSID','SYSID_THISMAV','FRAME_CLASS','SERVO1_FUNCTION','SERVO3_FUNCTION','ARMING_CHECK']:
 c.mav.param_request_read_send(h.get_srcSystem(),1,name.encode(),-1)
 deadline=time.monotonic()+3
 while time.monotonic()<deadline:
  m=c.recv_match(type='PARAM_VALUE',blocking=True,timeout=.5)
  if m and m.param_id==name:out['parameters'][name]=m.param_value;break
c.mav.request_data_stream_send(h.get_srcSystem(),1,mavutil.mavlink.MAV_DATA_STREAM_ALL,4,1)
deadline=time.monotonic()+8;counts={}
while time.monotonic()<deadline:
 m=c.recv_match(blocking=True,timeout=.5)
 if m:
  k=m.get_type();counts[k]=counts.get(k,0)+1
  if k in ['EKF_STATUS_REPORT','SYS_STATUS','GLOBAL_POSITION_INT','LOCAL_POSITION_NED','STATUSTEXT']:out[k]=m.to_dict()
out['message_counts']=counts;print(json.dumps(out,indent=2))
