"""Realism pass on the approved scenes: layout, camera moves and timing stay as they are; only surfaces, light and small physical details change."""
RP=np.random.default_rng(21)
def _n(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if a in n.inputs.keys() if hasattr(n.inputs,"keys") else False: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
def _noise(m,vec,scale,detail=6,rough=.6,dist=0.):
    t=m.node_tree.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=detail; t.inputs["Roughness"].default_value=rough; t.inputs["Distortion"].default_value=dist; m.node_tree.links.new(vec,t.inputs["Vector"]); return t.outputs[0]
def _map(m,s,a,b,c,d):
    r=m.node_tree.nodes.new("ShaderNodeMapRange"); [setattr(r.inputs[i],"default_value",v) for i,v in((1,a),(2,b),(3,c),(4,d))]; m.node_tree.links.new(s,r.inputs[0]); return r.outputs[0]
def _mul(m,I,f): # multiply whatever drives the base colour by a grey factor socket
    N=m.node_tree.nodes; K=m.node_tree.links.new; x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1
    if I.links: K(I.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=I.default_value
    K(f,x.inputs[7]); K(x.outputs[2],I)
def weather(m,stain=(.74,1.08),grit=(.86,1.12),ws=.55,rough=None,bump=.12,gs=420): # used surfaces: broad stains, fine grit, uneven sheen
    N=m.node_tree.nodes; K=m.node_tree.links.new; I=P(m).inputs; g=N.new("ShaderNodeNewGeometry").outputs["Position"]
    a=_noise(m,g,ws,9,.62,.8); b=_noise(m,g,gs,3,.7); c=_noise(m,g,ws*7,6,.65)
    _mul(m,I["Base Color"],_map(m,a,.36,.64,*stain)); _mul(m,I["Base Color"],_map(m,b,.35,.65,*grit)); _mul(m,I["Base Color"],_map(m,c,.3,.7,.92,1.05))
    if rough: K(_map(m,c,.32,.68,*rough),I["Roughness"])
    if bump:
        u=N.new("ShaderNodeBump"); u.inputs["Strength"].default_value=bump; u.inputs["Distance"].default_value=.0015; K(b,u.inputs["Height"])
        if I["Normal"].links: K(I["Normal"].links[0].from_socket,u.inputs["Normal"])
        K(u.outputs[0],I["Normal"])
weather(STONE,(.70,1.06),(.80,1.16),.42,(.30,.62),.35,300); weather(GRAN,(.72,1.12),(.75,1.3),.6,(.18,.46),.25,500); weather(WHITE,(.86,1.03),(.95,1.04),.35,None,.05); weather(GRAPH,(.94,1.05),(.88,1.12),1.3,(.27,.38),0)
_b=building
BLIND=mat("blind",(.62,.60,.56),0,.7); DESK=mat("desk",(.10,.09,.085),0,.6)
def building(M,w,d,fl,fh=4.3,seed=1,solar=True): # lived-in floors: blinds at different heights, furniture and plants behind the glass
    r=_b(M,w,d,fl,fh,seed,solar); g=np.random.default_rng(seed+50); n=int(w/1.6); w=n*1.6; L=[]; D=[]
    for k in range(fl):
        i=0
        while i<n:
            run=int(g.integers(2,7)); h=float(g.choice([0,0,0,.6,1.1,1.8,2.6]))
            if h: L+=[((-w/2+(j+.5)*1.6,.22,k*fh+fh-.75-h/2),(1.5,.015,h)) for j in range(i,min(n,i+run))]
            i+=run
        D+=[((x,float(g.uniform(1.2,2.6)),k*fh+.45),(float(g.uniform(.6,1.8)),.6,float(g.uniform(.7,1.3)))) for x in np.arange(-w/2+1.5,w/2-1,2.7) if g.random()<.8]
    if L: boxes(L,BLIND,0,"blinds",M)
    boxes(D,DESK,0,"desks",M); return r
def paint_finish(): # metallic silver under a clear lacquer: darker towards the edge, so the body is drawn by its reflections
    m=bpy.data.materials.get("Paint 1 Carmine")
    if not m: return
    N=m.node_tree.nodes; K=m.node_tree.links.new; I=P(m).inputs; I["Metallic"].default_value=.92; I["Roughness"].default_value=.27; I["Coat Weight"].default_value=1; I["Coat Roughness"].default_value=.006; I["Coat IOR"].default_value=1.62
    w=N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value=.42; r=N.new("ShaderNodeValToRGB"); K(w.outputs["Facing"],r.inputs[0]); r.color_ramp.elements[0].color=(.66,.68,.70,1); r.color_ramp.elements[1].color=(.20,.225,.26,1); r.color_ramp.elements[1].position=.92; K(r.outputs[0],I["Base Color"])
    g=N.new("ShaderNodeTexCoord").outputs["Object"]; v=N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=1400; K(g,v.inputs["Vector"]); u=N.new("ShaderNodeBump"); u.inputs["Strength"].default_value=.05; u.inputs["Distance"].default_value=.0004; K(v.outputs["Distance"],u.inputs["Height"]); K(u.outputs[0],I["Normal"])
    t=bpy.data.materials.get("Paint 2 Carmine")
    if t: q=P(t).inputs; q["Roughness"].default_value=.16; q["Coat Weight"].default_value=1; q["Coat Roughness"].default_value=.006
def mirror_world(): # what a polished car sees in reality: the dark front of the storage hall and a line of trees behind the camera. Seen in reflections only
    o=[boxes([((-34,0,4.2),(14,46,8.4)),((-30,-36,5),(18,16,10)),((-28,38,6),(20,20,12))],mat("mw",(.035,.042,.055),0,.35),0,"mw"),boxes([((-34,0,8.7),(16,49,.6))],WHITE,0,"mw2")]
    o+=[boxes([((-26.95,y,1.9),(.04,3.2,3.2)) for y in np.arange(-20,21,5)],mat("mww",(1,.9,.75),0,.5,em=1.6,emc=(1,.86,.66)),0,"mw3")]
    for q in o: q.visible_camera=False; q.visible_shadow=False; q.visible_diffuse=False
def finish():
    paint_finish()
    if SH in "14": mirror_world()
    s=bpy.data.objects.get("sun")
    if s and SH in "146": s.data.energy*=1.12; s.data.color=(1,.835,.655); s.data.angle=.0095
    if s and SH in "146":
        for n in S.world.node_tree.nodes:
            if n.type=="BACKGROUND": n.inputs[1].default_value*=.88
