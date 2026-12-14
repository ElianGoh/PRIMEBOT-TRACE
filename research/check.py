from pathlib import Path
import xml.etree.ElementTree as ET
import mujoco as m
import numpy as np
import subprocess

cache = Path(__file__).resolve().parent / 'cache'
for repo in sorted(cache.glob('*/.git')):
    print(repo.parent.name, subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo.parent,text=True).strip())
for robot, name, scene in [('q1','q1_v3','q1_v3'),('t1','T1-V2','scene_plane')]:
    base = cache / (robot+'-urdf')
    path = base/'urdf'/(name+'.urdf')
    root = ET.parse(path)
    meshes = { (path.parent/e.attrib['filename']).resolve() for e in root.findall('.//mesh') }
    assert all(f.stat().st_size > 84 for f in meshes)
    print(robot,len(root.findall('link')),len(meshes),'meshes')
    for file in [path,base/'xml'/(scene+'.xml')]:
        model = m.MjModel.from_xml_path(str(file))
        d = m.MjData(model)
        m.mj_forward(model,d)
        if file == path:
            from PIL import Image
            cam = m.MjvCamera()
            m.mjv_defaultCamera(cam)
            cam.lookat[:] = model.stat.center
            cam.distance = 1.55
            cam.azimuth = 145
            cam.elevation = -12
            with m.Renderer(model,height=480,width=480) as renderer:
                renderer.update_scene(d,camera=cam)
                Image.fromarray(renderer.render()).save(cache/(robot+'.png'))
        initial = d.xmat.copy()
        j = next(i for i,t in enumerate(model.jnt_type) if t==m.mjtJoint.mjJNT_HINGE)
        d.qpos[model.jnt_qposadr[j]] += .05
        m.mj_forward(model,d)
        assert np.max(abs(initial-d.xmat)) > .001
        for _ in range(10):
            m.mj_step(model,d)
        assert np.isfinite(d.qpos).all() and not any(d.warning.number)
        print(file.name,model.njnt,model.nu,model.ncam,model.joint(j).name,d.time)
