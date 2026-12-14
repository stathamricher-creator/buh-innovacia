"""Physical material refinements for Optical Intelligence 3.
Apply only to explicitly named material copies in a chosen native scene.
No global edits to legacy material definitions or website source.
"""
import bpy
def improve(m,role):
    m=m.copy();m.name='OI3 physical '+role
    t=m.node_tree;p=t.nodes.get('Principled BSDF');output=t.nodes.get('Material Output')
    assert p is not None and output is not None
    if role=='crystal':
        p.inputs['IOR'].default_value=1.49
        p.inputs['Transmission Weight'].default_value=1
        p.inputs['Roughness'].default_value=.032
        p.inputs['Base Color'].default_value=(.98,.99,1,1)
        absorption=t.nodes.new('ShaderNodeVolumeAbsorption')
        absorption.inputs['Color'].default_value=(.83,.94,1,1)
        absorption.inputs['Density'].default_value=.045
        t.links.new(absorption.outputs['Volume'],output.inputs['Volume'])
    elif role=='satin':
        p.inputs['IOR'].default_value=1.46
        p.inputs['Roughness'].default_value=.27
        p.inputs['Transmission Weight'].default_value=.84
        p.inputs['Base Color'].default_value=(.92,.96,.99,1)
        p.inputs['Coat Weight'].default_value=.08
    elif role=='paper':
        p.inputs['Roughness'].default_value=.74
        p.inputs['Base Color'].default_value=(.93,.915,.88,1)
        tex=t.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=210
        tex.inputs['Detail'].default_value=2
        bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12
        bump.inputs['Distance'].default_value=.003
        t.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    elif role=='aluminium':
        p.inputs['Metallic'].default_value=.96;p.inputs['Roughness'].default_value=.31
        key='Anisotropic IOR Level' if 'Anisotropic IOR Level' in p.inputs else 'Anisotropic'
        p.inputs[key].default_value=.48
        p.inputs['Base Color'].default_value=(.65,.71,.79,1)
        tangent=t.nodes.new('ShaderNodeTangent');tangent.direction_type='RADIAL';tangent.axis='Z'
        t.links.new(tangent.outputs['Tangent'],p.inputs['Tangent'])
    else:raise ValueError(role)
    return m
