"""Whole robot, every shipped part at its mate: all-pairs overlap, and hip fold against the shoulder.

Analysis tool, not a CI gate: it reports, it does not judge. Press fits and the servo discs
(servo.stl is thicker than the calipered servo) show up as small overlaps by design.
Run from anywhere:  .venv/bin/python hardware/cad/mate_audit.py
Findings of 2026-12-25: docs/cad-review-2026-12-25.md
"""
import functools, itertools, os, pathlib, sys
import numpy as np, trimesh, manifold3d as m3
os.chdir(pathlib.Path(__file__).resolve().parent)
sys.path.insert(0, '.')
from cad_assets import asset
from trimesh.transformations import translation_matrix as T, rotation_matrix as RM
R=lambda d,a,p=None: RM(np.radians(d),a,p)
CH='chassis/';LG='leg_v6/'
@functools.lru_cache(None)
def solid(path):
    m=trimesh.load(path); m.merge_vertices(digits_vertex=5)
    def mk(mm):
        me=m3.Mesh(np.asarray(mm.vertices,np.float32),np.asarray(mm.faces,np.uint32)); me.merge(); return m3.Manifold(me)
    s=mk(m)
    if s.is_empty() or s.status()!=m3.Error.NoError:
        out=[]
        for b in m.split(only_watertight=False):
            trimesh.repair.fill_holes(b); trimesh.repair.fix_normals(b)
            x=mk(b)
            if x.status()!=m3.Error.NoError or x.is_empty():
                x=m3.Manifold.hull_points(np.asarray(b.vertices,np.float32)) if len(b.vertices)>=4 else None
                if x is not None: HULL.append((path,len(b.faces)))
            if x is not None and not x.is_empty(): out.append(x if x.volume()>0 else x)
        s=m3.Manifold.batch_boolean(out,m3.OpType.Add)
    return s
HULL=[]
MY=np.diag([1.,-1,1,1]); HFA,HLAT,HZ=141.2,39.05,38.05
def place(haa=0,hfe=40,kfe=80,rear='yaw'):
    """hfe + = thigh toward the BACK of the robot, kfe + = knee bends backward, all four legs
    (as built: KNEE_FORWARD all False). Front thighs therefore fold toward the trunk, rear
    thighs away from it. In the CAD leg frame that is (hfe, kfe) in front, (-hfe, -kfe) behind."""
    P=[]
    add=lambda n,f,M=np.eye(4):P.append((n,str(f),M))
    for n in 'trunk riser_bay battery_pocket floor_plate head head_ear head_ear_L neck_bracket control_pod jetson_case_mount l2_adapter oled_tray case_slot_grommet jetson_clamp_bar'.split(): add(n,CH+n+'.stl')
    add('jetson_clamp_bar_-y',CH+'jetson_clamp_bar.stl',MY)
    add('power_board',CH+'power_board_model.stl')
    b=trimesh.load(CH+'jetson_case_ref.stl').bounds;c=b.mean(0)
    add('jetson_case',CH+'jetson_case_ref.stl',T([-6.85-c[0],-c[1],71.9-b[0][2]]))
    for s in(1,-1): add(f'skid{s:+d}',CH+'skid_rail.stl',T([-55,s*15-6,-39.2]))
    M2=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])
    add('D456',CH+'d456_ref.stl',T([143,0,111.5])@R(27,[0,1,0])@M2@T([0,0,26]))
    add('L2',CH+'l2_ref.stl',T([126.5,0,133])@R(-22,[0,0,1])@T([-7.7,-14.66,6.7]))
    for end,e in((1,'F'),(-1,'R')):
        S=np.array([[0,end,0,end*HFA],[1,0,0,0],[0,0,1,HZ],[0,0,0,1.]])
        add('shoulder_'+e,LG+('shoulder_sw1.stl' if end>0 else 'shoulder.stl'),S)
        add('plate_R_'+e,LG+'shoulder_plate.stl',S);add('plate_L_'+e,LG+'shoulder_plate_L.stl',S)
        add('lead_grommet_'+e,CH+'lead_notch_grommet.stl',S)
    Mf=T([33.8,11.6,-9.5])@R(180,[0,0,1])@R(90,[0,1,0])
    sv=T([-12.5,0,0]); flip=R(180,[0,0,1])
    cp=R(-90,[0,1,0])@R(90,[1,0,0])
    def leg(s):
     H=R(s*hfe,[1,0,0],[33.8,11.6,-9.5])@Mf; K=H@T([106.9,0,0])@R(s*kfe,[0,0,1])
     return [('coax',LG+'coax_R.stl',np.eye(4)),('hfe_block',LG+'coax_hfe_block.stl',np.eye(4)),
     ('servo_haa',asset('servo.stl'),cp@sv),
     ('femur',LG+'femur_R.stl',H),('servo_hfe',asset('servo.stl'),H@flip@sv),
     ('knee_arm',LG+'knee_arm.stl',H@T([59,0,17.75])),
     ('tibia',LG+'tibia_R.stl',K),('servo_kfe',asset('servo.stl'),K@flip@sv),
     ('strap_tib',LG+'strap.stl',K@T([31,0,17.9])),
     ('strap_coax',LG+'strap.stl',T([0,-18.55,-31])@R(90,[1,0,0])@R(90,[0,0,1])),
     ('knee_bumper',LG+'knee_bumper.stl',K),
     ('shoe',asset('SM3_Foot.stl'),K@T([129,0,-30.5])@R(54,[0,0,1])@T([0,-7.,0]))]
    S=np.array([[0,1,0,HFA],[1,0,0,0],[0,0,1,HZ],[0,0,0,1.]])
    base=S@T([HLAT,0,0])@MY   # as in preview: MIR is y in leg frame = x in trunk
    roll=R(haa,[0,1,0])
    yaw=R(180,[0,0,1]) if rear=='yaw' else T([-2*HFA,0,0])
    W={'F+y':base,'F-y':MY@base}
    if rear=='yaw': W['R+y']=yaw@MY@base; W['R-y']=yaw@base
    else: W['R+y']=yaw@base; W['R-y']=yaw@MY@base
    for c,B in W.items():
        for n,f,M in leg(-1 if c[0]=='R' and rear=='yaw' else 1): add(f'{c}:{n}',f,B@roll@M)
    return P
def put(P):
    out=[]
    for n,f,M in P:
        s=solid(f).transform(np.asarray(M[:3],float)); out.append((n,s,np.array(s.bounding_box()).reshape(2,3)))
    return out
def pairs(S,minvol=0.5,gap=None):
    hits=[];near=[]
    for (a,A,ba),(b,B,bb) in itertools.combinations(S,2):
        if (ba[0]>bb[1]+.6).any() or (bb[0]>ba[1]+.6).any(): continue
        X=A^B; v=X.volume()
        if v>minvol:
            bx=np.array(X.bounding_box()).reshape(2,3); hits.append((v,a,b,bx.round(1).tolist()))
        if gap: 
            near.append((a,b,A.min_gap(B,gap) if v<=minvol else -1))
    return sorted(hits,reverse=True),near
if __name__=='__main__':
    S=put(place()); print(len(S),'parts placed')
    for x in pairs(S)[0]: print('%8.1f mm3  %s | %s  %s'%x)
    fixed=[s for n,s,_ in put([p for p in place() if p[0] in('shoulder_F','plate_R_F','plate_L_F','trunk')])]
    print('largest fold toward the trunk before a front leg meets the shoulder or trunk:')
    for haa in(-40,-20,0,10,15):      # + = inboard here
        last=None
        for hfe in range(0,62,2):
            L=[p for p in place(haa,hfe,80) if p[0][:4]=='F+y:' and p[0][4:] in('femur','servo_hfe','knee_arm','tibia')]
            if any((o^s).volume()>.2 for _,s,_ in put(L) for o in fixed): break
            last=hfe
        print('  haa',haa,'fold',last)
