import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
DIR = "/Game/VFX/DZ1/Materials"

def fresh(name, cls, factory):
    sub = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    if EAL.does_asset_exist(DIR + '/' + name):
        sub.close_all_editors_for_asset(unreal.load_asset(DIR + '/' + name))
    p = DIR + "/" + name
    if EAL.does_asset_exist(p):
        EAL.delete_asset(p)
    return AT.create_asset(name, DIR, cls, factory)

def make_master(name, blend):
    m = fresh(name, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", blend)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("used_with_niagara_sprites", True)
    m.set_editor_property("two_sided", True)
    pc = MEL.create_material_expression(m, unreal.MaterialExpressionParticleColor, -600, -170)
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -860, 120)
    center = MEL.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -860, 230)
    center.set_editor_property("r", 0.5)
    center.set_editor_property("g", 0.5)
    radius = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -860, 350)
    radius.set_editor_property("r", 0.5)
    hard = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -860, 450)
    hard.set_editor_property("parameter_name", "Hardness")
    hard.set_editor_property("default_value", 0.0)
    sm = MEL.create_material_expression(m, unreal.MaterialExpressionSphereMask, -600, 180)
    MEL.connect_material_expressions(uv, "", sm, "A")
    MEL.connect_material_expressions(center, "", sm, "B")
    MEL.connect_material_expressions(radius, "", sm, "Radius")
    MEL.connect_material_expressions(hard, "", sm, "Hardness")
    mask_alpha = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -380, 60)
    MEL.connect_material_expressions(sm, "", mask_alpha, "A")
    MEL.connect_material_expressions(pc, "A", mask_alpha, "B")
    df = MEL.create_material_expression(m, unreal.MaterialExpressionDepthFade, -600, 560)
    df.set_editor_property("fade_distance_default", 12.0)
    soft = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -380, 300)
    MEL.connect_material_expressions(mask_alpha, "", soft, "A")
    MEL.connect_material_expressions(df, "", soft, "B")
    mask_alpha = soft
    if blend == unreal.BlendMode.BLEND_ADDITIVE:
        em = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, -80)
        MEL.connect_material_expressions(pc, "RGB", em, "A")
        MEL.connect_material_expressions(mask_alpha, "", em, "B")
        MEL.connect_material_property(em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        MEL.connect_material_property(pc, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        MEL.connect_material_property(mask_alpha, "", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m

def make_instance(name, parent, hardness):
    mi = fresh(name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, parent)
    MEL.set_material_instance_scalar_parameter_value(mi, "Hardness", hardness)
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi

for n in ["MI_FX_Glow", "MI_FX_Smoke", "MI_FX_Debris"]:
    if EAL.does_asset_exist(DIR + "/" + n):
        unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(unreal.load_asset(DIR + "/" + n))
        EAL.delete_asset(DIR + "/" + n)
add = make_master("M_FX_Additive", unreal.BlendMode.BLEND_ADDITIVE)
tr = make_master("M_FX_Translucent", unreal.BlendMode.BLEND_TRANSLUCENT)
make_instance("MI_FX_Glow", add, 0.0)
make_instance("MI_FX_Smoke", tr, 0.0)
make_instance("MI_FX_Debris", tr, 0.8)
print(EAL.list_assets(DIR))




