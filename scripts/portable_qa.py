#!/usr/bin/env python3
"""Run from any location; requires Python 3 and Docker Compose only."""
import hashlib,json,os,re,subprocess,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parents[1]
c=json.loads(subprocess.check_output(['docker','compose','-f',str(root/'compose.shishigawa.multi.yaml'),'config','--format','json'],cwd=root))
for name,s in c['services'].items():
 b=s['build']; assert Path(b['context'])==root
 assert (root/b['dockerfile']).is_file()
 for v in s.get('volumes',[]):
  if v['type']=='bind':
   p=Path(v['source']); assert p.exists(),p
   assert p==Path('/tmp/.X11-unix') or p.is_relative_to(root),p
for i in range(1,4):
 sitl=c['services'][f'ardupilot-sitl{i}']; mav=c['services'][f'mavros{i}']; cam=c['services'][f'camera-streamer{i}']
 assert sitl['image']=='asv-ardupilot-sitl-multi:latest'
 assert mav['image']=='asv-mavros-multi:humble' and cam['image']=='asv-multi-camera-streamer:humble'
 assert sitl['environment']['SITL_SYSID']==str(i)
 assert sitl['environment']['SITL_INSTANCE']==str(i-1)
 assert mav['environment']['FCU_URL']==f'tcp://ardupilot-sitl{i}:{5760+(i-1)*10}'
 assert mav['environment']['MAVROS_NAMESPACE']==f'/asv{i}'
 assert mav['environment']['SYSTEM_ID']==str(i) and mav['environment']['TARGET_SYSTEM_ID']==str(i)
 assert mav['environment']['GCS_URL'].endswith(':'+str(14550+i))
 assert cam['environment']['IMAGE_TOPIC']==f'/asv{i}/camera/front/image'
 model=ET.parse(root/f'models/asv{i}/model.sdf').getroot()
 assert model.findtext('.//fdm_port_in')==str(9002+(i-1)*10)
 assert model.find(f".//topic[.='/asv{i}/camera/front/image']") is not None
assert c['services']['gazebo-shishigawa']['image']=='asv-gazebo-multi:harmonic'
for f in ['sitl-entrypoint.sh','mavros-entrypoint.sh','asv1.parm','generate_multi_world.py']:
 assert (root/'scripts'/f).is_file()
world=root/'worlds/shishigawa_test/worlds/shishigawa_rectangular_water_debug.sdf'; assert world.is_file()
for f in [world,*root.glob('models/*/model.sdf')]:
 doc=ET.parse(f)
 for element in doc.iter():
  value=(element.text or '').strip()
  if value.startswith(('model://','models://')):
   rel=value.split('://',1)[1]; p=root/'models'/rel; assert p.exists(),(f,value)
  elif element.tag in ['uri','albedo_map','normal_map','vertex','fragment'] and value and not value.startswith(('model://','http')):
   assert not Path(value).is_absolute(),(f,value)
   assert (f.parent/value).exists(),(f,value)
for a in json.loads((root/'asset-manifest.json').read_text()):
 assert hashlib.sha256((root/a['file']).read_bytes()).hexdigest()==a['sha256'],a['file']
for f in root.rglob('*'):
 assert not f.is_symlink(),f
 if f.is_file() and f.suffix in ['.yaml','.sh','.py','.md','.sdf','.config']:
  assert '/home/'+'hiro' not in f.read_text(errors='replace'),f
for f in root.glob('docker/*/Dockerfile'):
 assert not re.search(r'^FROM asv-',f.read_text(),re.M),f
 for source in re.findall(r'^COPY\s+(\S+)',f.read_text(),re.M): assert (root/source).exists(),(f,source)
with tempfile.TemporaryDirectory() as td:
 env=dict(os.environ,BASE_WORLD=str(world),GENERATED_WORLD=td+'/multi.sdf')
 subprocess.check_call(['python3',str(root/'scripts/generate_multi_world.py')],env=env)
 w=ET.parse(env['GENERATED_WORLD']).getroot().find('world'); base=ET.parse(world).getroot().find('world')
 assert len(w.findall('include'))==len(base.findall('include'))+2
 for n in (1,2,3): assert any(x.findtext('name')==f'asv{n}' for x in w.findall('include'))
 for old,new in zip(list(base),list(w)): assert ET.tostring(old).strip()==ET.tostring(new).strip()
print('PASS: compose, relative mounts, 4 image recipes, 3 SYSIDs/ports/namespaces/cameras, model URIs, asset hashes, unchanged base world, no external home paths')
