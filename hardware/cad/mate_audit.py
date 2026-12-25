"""Whole robot, every shipped part at its mate: all-pairs overlap, standing and over the gaits.

GATE (--check): exact solids, so nothing depends on where a sample point fell, and no part
pair is left out. Every overlap must be in KNOWN, with a size limit and a reason. A new pair,
a known one that grew, or a KNOWN row that no longer matches anything all fail: the shoulder
feet stood in the trunk ribs for months behind an exclusion that nobody read again.
It does not see access (chassis/access_check.py), nor parts that touch without overlapping.
Run:       python mate_audit.py [--check]          # without --check: report + fold limit
Sabotage:  python mate_audit.py --check --from DIR # STLs in DIR replace the shipped ones
Findings of 2026-12-25: docs/cad-review-2026-12-25.md
"""
import functools, itertools, multiprocessing, os, pathlib, re, sys
import numpy as np, trimesh, manifold3d as m3
os.chdir(pathlib.Path(__file__).resolve().parent)
sys.path.insert(0, '.')
from cad_assets import asset
import parts_model as pm
from trimesh.transformations import translation_matrix as T, rotation_matrix as RM
R=lambda d,a,p=None: RM(np.radians(d),a,p)
CH='chassis/';LG='leg_v6/'
ALT=pathlib.Path(sys.argv[sys.argv.index('--from')+1]) if '--from' in sys.argv else None
assert ALT is None or list(ALT.glob('*.stl')), '--from: no STL in %s'%ALT
# SCREW HEADS as bodies (2026-12-25). They are in no STL, so no overlap check saw them: 16 of
# them stood inside the hip roll servos. host part -> [(kind, points toward, seats)] in the
# host's own frame. Kinds: C socket cap 5.5x3, B button 5.7x1.65, K countersunk 90 deg (ISO
# 4762 / 7380 / 10642, M3). check() also pulls every head 0.3 into its host and wants material
# there, so a bolt that moves in the .scad and not here fails instead of passing in thin air.
_bcd=lambda f,r=7.0: [f(r*c,r*d) for c in(.7071,-.7071) for d in(.7071,-.7071)]
def _trunk_screws():
    s=open(LG+'shoulder.scad').read()
    g=lambda n: eval(re.search(r'^%s\s*=\s*(\[.*?\]);'%n,s,re.M).group(1))
    return g('TRUNK_SCREWS')+[g('RISER_SCREW')]
HEADS={
 'knee_arm':[('B',(0,0,1),_bcd(lambda a,b:(47.9+a,b,4.0))),('C',(0,0,1),[(x,y,2.2) for x in(6,16) for y in(-8,8)])],
 'femur':[('B',(0,0,-1),_bcd(lambda a,b:(106.9+a,b,-24.2)))],
 'coax':[('K',(-1,0,0),_bcd(lambda a,b:(13.3,11.6+a,-9.5+b)))],
 'hfe_block':[('B',(1,0,0),_bcd(lambda a,b:(58.0,11.6+a,-9.5+b))),('C',(1,0,0),[(57.2,y,11.7) for y in(5,18)])],
 'plate':[('B',(0,1,0),_bcd(lambda a,b:(39.05+a,21.75,b))),('C',(0,0,1),[(x,y,42.9) for x in(27,51) for y in(6.2,14)])],
 'shoulder':[('C',(0,1,0),[(k*x,-73.7,z) for k in(1,-1) for x,z in _trunk_screws()]),
             ('C',(0,-1,0),[q for k in(1,-1) for q in _bcd(lambda a,b:(k*39.05+a,-30.35,b))])],
}
def heads(host,pull=0.,mirror=False):
    out=[]
    for kind,u,seats in HEADS[host]:
        d,h={'C':(5.5,3.),'B':(5.7,1.65),'K':(5.5,1.25)}[kind]
        c=m3.Manifold.cylinder(h,d/2,d/2,32) if kind!='K' else m3.Manifold.cylinder(h,2.75,1.5,32).mirror([0,0,1])
        A=trimesh.geometry.align_vectors([0,0,1],u)
        out+=[c.transform((T(np.array(q)-pull*np.array(u))@A)[:3]) for q in seats]
    return [o.mirror([1,0,0]) for o in out] if mirror else out
# cable clip corner in its host's frame; the clip's tie holes land on the zip pair 9 further in x
CLIPS={'femur':(75,0,-26.6),'tibia':(49,0,-22.2)}
def hip_ties():
    """coax frame, 2.5 x 1.2 mm ties: the hip clip's two (hole, tunnel, under the clip with the
    tie's head there, up the outside wall) and the connector bay's one (through both holes, back around the +y face)"""
    box=lambda a,b: m3.Manifold.cube([b[i]-a[i] for i in range(3)]).translate(a)
    half=[box(a,b) for a,b in (([8.2,15.75,-36.6],[16,18.25,-35.4]),([8.2,15.75,-42.4],[9.4,18.25,-35.4]),
        ([8.2,15.75,-42.4],[16,18.25,-41.2]),([14.8,15.75,-42.4],[16,18.25,-35.4]),([9.6,14.4,-46.2],[14.6,19.6,-42.4]),
        ([14.3,18.4,-28.25],[15.5,23.5,-25.75]),([0,22.3,-28.25],[15.5,23.5,-25.75]))]
    return m3.Manifold.batch_boolean(half+[x.mirror([1,0,0]) for x in half],m3.OpType.Add)
@functools.lru_cache(None)
def solid(path):
    if path.startswith('part:'): return pm.solid(*path[5:].split(':',1))      # bought and soft parts, screws
    if path=='heads:hip_ties': return hip_ties()
    if path.startswith('heads:'):
        return m3.Manifold.batch_boolean(heads(path[6:].rstrip('-'),mirror=path[-1]=='-'),m3.OpType.Add)
    if ALT and (ALT/pathlib.Path(path).name).exists():
        path=str(ALT/pathlib.Path(path).name); print('   (using %s)'%path)
    m=trimesh.load(path); m.merge_vertices(digits_vertex=5)
    def mk(mm):
        me=m3.Mesh(np.asarray(mm.vertices,np.float32),np.asarray(mm.faces,np.uint32)); me.merge()
        try: x=m3.Manifold(me)
        except Exception as e:                          # manifold3d 4 raises, 3 returns a status
            if type(e).__name__!='ManifoldError': raise
            return None
        return None if x.is_empty() or x.status()!=m3.Error.NoError else x
    s=mk(m)
    if s is None:
        out=[]
        for b in m.split(only_watertight=False):
            trimesh.repair.fill_holes(b); trimesh.repair.fix_normals(b)
            x=mk(b)
            if x is None:
                x=m3.Manifold.hull_points(np.asarray(b.vertices,np.float32)) if len(b.vertices)>=4 else None
                if x is not None: HULL.append((path,len(b.faces)))
            if x is not None and not x.is_empty(): out.append(x)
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
    for n in 'trunk riser_bay battery_pocket floor_plate head head_ear head_ear_L neck_bracket control_pod jetson_case_mount l2_adapter oled_tray jetson_clamp_bar'.split(): add(n,CH+n+'.stl')
    add('jetson_clamp_bar_-y',CH+'jetson_clamp_bar.stl',MY)
    add('power_board',CH+'power_board_real.stl');add('logic_board',CH+'logic_board_real.stl')
    add('fuse_bracket',CH+'fuse_bracket.stl',pm.FUSE)
    for n,*_ in pm.names('trunk'): add(n,'part:trunk:'+n)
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
        
        for s in(1,-1): add(f'grommet{s:+d}_'+e,LG+'grommet_insert.stl',S@T([32*s,-72.5,-26])@R(90,[1,0,0]))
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
     ('ties_coax','heads:hip_ties',np.eye(4)),*((n,'part:leg:'+n,{'I':np.eye(4),'H':H,'K':K}[f]) for n,f,*_ in pm.names('leg')),
     ('clip_femur',LG+'cable_clip.stl',H@T(CLIPS['femur'])@R(180,[1,0,0])),
     ('clip_tibia',LG+'cable_clip.stl',K@T(CLIPS['tibia'])@R(180,[1,0,0])),
     ('hip_clip',LG+'hip_clip.stl',T([0,0,-38.4])@R(180,[0,1,0])),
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
# (part, part, largest overlap in mm3, why it is there). Regex, full match, either order.
KNOWN=[
 (r'.*:tibia',r'.*:knee_bumper',200,'TPU squeeze fit on the blade'),
 (r'plate_.*',r'.*:servo_haa',140,'servo.stl disc is 0.6 thicker than the calipered servo'),
 (r'.*:knee_arm',r'.*:servo_kfe',135,'same disc'),
 (r'.*:coax',r'.*:servo_hfe',135,'same disc; it is lobed, so 118 to 129 with the angle'),
 (r'shoulder_.',r'lead_grommet_.',56,'TPU grommet clipped on the notch'),
 (r'shoulder_.',r'grommet.*',100,'TPU grommet O12.7 squeezed into its O12 hole'),
 (r'.*:servo_...',r'.*:screw .*',70,'screw threads in the servo horn, wheel or case'),
 (r'.*:servo_haa',r'screw roll, .*',70,'screw threads in the servo horn or wheel; the servo is drawn as one body, so its holes turn away'),
 (r'screw lidar to adapter',r'L2',115,'screw threads in the lidar base'),
 (r'screw camera',r'D456',42,'screw threads in the camera'),
 (r'SW1',r'shoulder_F',3,'square switch body, 1 mm corner radius in the hole'),
 (r'clamp_pads',r'jetson_case',60,'soft pad squeezed on the case'),
 (r'.*_board',r'standoffs_.*',1.5,'round hole drawn with few facets'),
 (r'trunk',r'plain nut, .*',1,'nut in the stock slot'),
]
def judge(hits,used):
    """-> the hits that no KNOWN row covers"""
    bad=[]
    for v,a,b,box in hits:
        k=[i for i,(x,y,_,_) in enumerate(KNOWN) if any(re.fullmatch(x,p) and re.fullmatch(y,q) for p,q in((a,b),(b,a)))]
        used.update(k)
        if not any(v<=KNOWN[i][2] for i in k): bad.append((v,a,b,box))
    return bad
def gait_poses(leg,n=12):
    """one leg's (haa, hfe, kfe) in place()'s signs: n phases of the trot and of the crawl, and the
    trot's deepest fold with the hip rolled in and out. From the gait code, not retyped."""
    src=pathlib.Path(__file__).resolve().parents[2]/'ros2_ws'/'src'
    sys.path[:0]=[str(src/'nova_ops'),str(src/'nova_locomotion')]
    from nova_locomotion.gait import crawl, trot
    from nova_locomotion.kinematics.leg_ik import KNEE_FORWARD, LEG_SIDE, LegParams, solve_side
    out=[]
    for g,par in((trot,trot.TrotParams()),(crawl,crawl.CrawlParams())):
        for i in range(n):
            t=np.degrees(solve_side(LEG_SIDE[leg],g.all_feet(i/n,par)[leg],LegParams(),KNEE_FORWARD[leg]))
            assert t[2]<0, 'a knee bends forward: place() assumes backward'
            out.append((-t[0],t[1],-t[2]))
    deep=max(out,key=lambda q:q[1])
    return out+[(h,)+deep[1:] for h in(10,-20)]+[(0,0,5),(0,0,60),(0,0,109)]     # + = inboard; knee range
NAME={'F+y':'FL','F-y':'FR','R+y':'RL','R-y':'RR'}
def walk(corner):
    """one leg over the gait poses, against itself and every part that is not a leg"""
    fixed=put([p for p in place() if ':' not in p[0]]); hits=[]; n=0
    for q in gait_poses(NAME[corner]):
        leg=put([p for p in place(*q) if p[0].startswith(corner+':')])
        n+=len(leg)*(len(leg)-1)//2; hits+=pairs(leg,.2)[0]
        for m in leg:
            for f in fixed:
                n+=1; hits+=pairs([f,m],.2)[0]
    return corner,n,hits
def seats():
    """every head: free where it sits, material 0.3 further in -> list of the ones that are not"""
    bad=[]; n=0
    for host,f in dict(knee_arm='knee_arm',femur='femur_R',coax='coax_R',hfe_block='coax_hfe_block',plate='shoulder_plate',shoulder='shoulder').items():
        H=solid(LG+f+'.stl')
        for i,(a,b) in enumerate(zip(heads(host),heads(host,.3))):
            n+=1; inside,under=(a^H).volume(),(b^H).volume()
            if inside>.2 or under<1: bad.append('%s head %d: %.1f mm3 inside its part, %.1f under it'%(host,i,inside,under))
    print(n,'screw heads,',len(bad),'without a seat')
    ties=[m3.Manifold.cylinder(14,1.3,1.3,24).translate([9,y,-10]) for y in(5,-5)]
    for host,q in CLIPS.items():
        H=solid(LG+host+'_R.stl'); at=lambda s,d=0:s.transform((T(np.array(q)+[0,0,d])@R(180,[1,0,0]))[:3])
        area=(at(solid(LG+'cable_clip.stl'),.3)^H).volume()/.3; stuck=sum((at(t)^H).volume() for t in ties)
        print('cable clip on %s x%d: %.0f mm2 of 288 on the part, tie holes %s'%(host,q[0]+9,area,'open' if stuck<.2 else 'BLOCKED'))
        if area<60 or stuck>.2: bad.append('cable clip on %s does not sit or its tie does not pass'%host)
    # hip clip: on the coax bottom face, and its slot over the tunnel exit (cable room 18 x 5 down the middle)
    M=T([0,0,-38.4])@R(180,[0,1,0]); H=solid(LG+'coax_R.stl'); c=solid(LG+'hip_clip.stl').transform(M[:3])
    area=(c.translate([0,0,.3])^H).volume()/.3; way=m3.Manifold.cube([18,5,10]).translate([-9,14.4,-46]); stuck=(way^(H+c)).volume()
    print('hip clip: %.0f mm2 on the coax, cable way %s'%(area,'open' if stuck<.2 else 'BLOCKED %.1f'%stuck))
    if area<200 or stuck>.2: bad.append('hip clip does not sit or covers the tunnel exit')
    return bad
def check():
    S=put(place()); used=set(); hits,_=pairs(S)
    print(len(S),'parts,',len(S)*(len(S)-1)//2,'pairs standing;',len(hits),'overlap')
    bad=judge(hits,used)
    # spawn: manifold's threads are running by now, and a fork (Linux default) can hang on them
    with multiprocessing.get_context('spawn').Pool(4) as pool:
        for c,n,h in pool.map(walk,NAME):
            b=judge(h,used); print(' ',c,len(gait_poses(NAME[c])),'gait poses,',n,'pairs:',len(b),'not known')
            worst={}
            for x in b: worst[x[1:3]]=max(worst.get(x[1:3],x),x)
            bad+=worst.values()
    for x in bad: print('FAIL %8.1f mm3  %s | %s  %s'%tuple(x))
    noseat=seats()
    for x in noseat: print('FAIL',x)
    stale=[KNOWN[i] for i in range(len(KNOWN)) if i not in used]
    for k in stale: print('FAIL KNOWN row matches nothing, delete it: %s | %s'%k[:2])
    print('==','FAIL' if bad or stale or noseat else 'PASS'); sys.exit(bool(bad or stale or noseat))
if __name__=='__main__':
    if '--check' in sys.argv: check()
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
