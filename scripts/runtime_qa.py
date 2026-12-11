#!/usr/bin/env python3
import json,subprocess,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cmd=['docker','compose','-f',str(root/'compose.shishigawa.multi.yaml')]
def run(args): return subprocess.check_output(cmd+args,text=True,stderr=subprocess.STDOUT)
rows=[json.loads(x) for x in run(['ps','--format','json']).splitlines() if x.strip()]
assert len(rows)==10 and all(x['State']=='running' for x in rows),rows
for i in range(1,4):
 deadline=time.monotonic()+60
 state=''
 while time.monotonic()<deadline:
  try:
   state=run(['exec','-T',f'mavros{i}','bash','-c',f'source /opt/ros/humble/setup.bash; timeout 10 ros2 topic echo /asv{i}/mavros/state mavros_msgs/msg/State --once --no-daemon'])
   if 'connected: true' in state: break
  except subprocess.CalledProcessError as e: state=e.output
  time.sleep(1)
 assert 'connected: true' in state,state
 log=run(['logs','--no-color',f'camera-streamer{i}'])
 assert 'First image received' in log and 'Streaming status: frames=' in log,log[-2000:]
 print(f'ASV{i}: MAVROS connected, camera frames streaming')
print('PASS: all 10 services running; all 3 MAVROS connected and cameras streaming')
