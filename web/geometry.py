import cadquery as cq, math, json
from pathlib import Path
for n,key in [('apcsf','APC'),('gwssf','GWS')]:
    rows=[list(map(float,x.split())) for x in Path('dist/'+n+'.txt').read_text().splitlines()[1:] if x.strip()]
    def section(r,c,b):
        a=math.radians(b)
        def p(u,s):
            t=.60*(.2969*math.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1036*u**4)
            y=(u-.5)*c*127
            z=(s*t+.08*u*(1-u))*c*127
            return cq.Vector(r*127,y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a))
        us=[.5-.5*math.cos(i*math.pi/24) for i in range(25)]
        return cq.Wire.assembleEdges([cq.Edge.makeSpline([p(u,s) for u in us]) for s in [1,-1]])
    blade=cq.Solid.makeLoft([section(*row) for row in [[.075,.085,12]]+rows],ruled=True)
    hub=cq.Workplane('XY').circle(12).circle(3).extrude(5,both=True).edges('%CIRCLE').fillet(.7).val()
    solid=hub.fuse(blade,blade.rotate((0,0,0),(0,0,1),180))
    assert solid.isValid() and len(solid.Solids())==1
    solid.exportStep('dist/'+key+'.step')
    loaded=cq.importers.importStep('dist/'+key+'.step').val()
    assert loaded.isValid()
    verts,tri=solid.tessellate(.12,.24)
    print(n,len(tri),solid.BoundingBox().xlen)
    Path('dist/'+key+'.json').write_text(json.dumps({'sections':rows,'v':[[round(i,4) for i in v.toTuple()] for v in verts],'t':tri},separators=(',',':')))
