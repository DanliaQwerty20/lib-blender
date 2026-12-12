"""Build reusable static collections from our own scene, without modifying it."""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parent
src = root.parent / 'production/kakhovka/v2/opening.blend'
for name, node in [('blue_cap','B1 | roll'),('boat','L1 | boat motion')]:
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    bpy.context.scene.frame_set(1)
    obj = bpy.data.objects[node]
    collection = bpy.data.collections.new(name)
    for child in [obj,*obj.children_recursive]:
        child.animation_data_clear()
        collection.objects.link(child)
    obj.parent = None
    obj.location = (0,0,0)
    obj.rotation_euler = (0,0,0)
    if name == 'boat':
        # The opening camera never sees the stern or bottom. Close them for other shots.
        def panel(label, points):
            data = bpy.data.meshes.new(label)
            data.from_pydata(points, [], [tuple(range(len(points)))])
            data.materials.append(bpy.data.materials['L1 | painted green'])
            piece = bpy.data.objects.new(label, data)
            piece.parent = obj
            collection.objects.link(piece)
            piece.modifiers.new('Sheet', 'SOLIDIFY').thickness = .014
        panel('Transom', [(-.77,-2,.35),(-.5852,-2,-.15),(.5852,-2,-.15),(.77,-2,.35)])
        stations = [(-2,.77),(.6,.75),(1.32,.6),(1.88,.27),(1.99,0)]
        panel('Keel', [(x*.76,y,-.15) for y,x in stations]+[(-x*.76,y,-.15) for y,x in stations[-2::-1]])
        for i, ((a,x),(b,y)) in enumerate(zip(stations,stations[1:])):
            u = x*(.76+.24*.191/(.5+.1*max(0,a-.6)))
            v = y*(.76+.24*.191/(.5+.1*max(0,b-.6)))
            verts = [(-u,a,.041),(u,a,.041),(v,b,.041)]
            if v: verts.append((-v,b,.041))
            panel(f'Deck {i}', verts)
    bpy.data.libraries.write(str(root/'assets'/f'{name}.blend'), {collection},compress=True,fake_user=True)
