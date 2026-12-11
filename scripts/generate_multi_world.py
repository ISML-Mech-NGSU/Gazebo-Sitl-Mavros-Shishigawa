import os, math, xml.etree.ElementTree as ET
from pathlib import Path
src=Path(os.environ['BASE_WORLD'])
dst=Path(os.environ['GENERATED_WORLD'])
tree=ET.parse(src)
world=tree.getroot().find('world')
asv1=next(x for x in world.findall('include') if x.findtext('uri')=='model://asv1')
pose=[float(v) for v in asv1.findtext('pose').split()]
for number,distance in [(2,3.0),(3,6.0)]:
    name=f'asv{number}'
    assert not any(x.findtext('name')==name for x in world.findall('include'))
    p=pose.copy()
    p[0]-=distance*math.cos(pose[5])
    p[1]-=distance*math.sin(pose[5])
    inc=ET.SubElement(world,'include')
    ET.SubElement(inc,'uri').text=f'model://{name}'
    ET.SubElement(inc,'name').text=name
    ET.SubElement(inc,'pose').text=' '.join(format(v,'.17g') for v in p)
ET.indent(tree)
tree.write(dst,encoding='utf-8',xml_declaration=True)
