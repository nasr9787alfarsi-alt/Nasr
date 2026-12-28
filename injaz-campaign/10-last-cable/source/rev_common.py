# shared by the revised shots: takes the car, campus and coil parts from the test scenes, and adds the revised platform
exec(open(__file__.replace("film.py","station.py")).read().split("S.render.use_motion_blur=False")[0].replace('SHOT=os.environ["SHOT"]; ','SHOT="lib"; '))
_s=open(__file__.replace("film.py","story.py")).read(); exec("CS=2.05; PAD=24.5; UPZ=np.array([0,0,1.])\n"+_s[_s.index("def ghost("):_s.index('P["turns"]=7')]+_s[_s.index("def key("):_s.index("def pad(")])
def group(M,o0): # move everything created since o0
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in o0 and not o.parent]: o.matrix_world=M@o.matrix_world
def platform2(ringm,cover=True): # flush stone-and-glass bay, long axis = car axis
    box((0,0,-1.8),(190,84,3.6),SLAB,.5); cyl((0,0,-.9),PAD+1.6,1.9,TRIM,(0,0,0)); ringt(PAD-1.6,.35,ringm,.34)
    if cover: cyl((0,0,-.35),PAD-2.6,.8,mat("cover",(.03,.045,.065),.2,.18,coat=1),(0,0,0))
    for y in(-38,38): box((0,y,.03),(178,.7,.12),ringm,0)
def platform_open(ringm,cutters=()): # the same platform with an open recess that receives the coil; also cuts the paving below it
    sl=box((0,0,-1.8),(190,84,3.6),SLAB,.5); ct=cyl((0,0,0),PAD-.6,3.4,SLAB,(0,0,0)); ct.hide_render=True; ct.hide_viewport=True; ct.name="cutter"
    cyl((0,0,-1.55),PAD-.5,.5,mat("well",(.075,.10,.14),.2,.3,coat=1),(0,0,0)); ringt(PAD-.4,.12,TRIM,.5); ringt(PAD-1.7,-.95,ringm,.42)
    for r_ in(9.6,20.6): ringt(r_,-1.2,ringm,.13) # faint outline of the place the coil will take
    for y in(-38,38): box((0,y,.03),(178,.7,.12),ringm,0)
    cut(sl,ct); return ct
def cut(o,ct): b=o.modifiers.new("b","BOOLEAN"); b.object=ct; b.operation="DIFFERENCE"
def cutpaving(ct): [cut(o,ct) for o in bpy.data.objects if o.type=="MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in("stone","seam_","dkstone") and o.name!="cutter"]
