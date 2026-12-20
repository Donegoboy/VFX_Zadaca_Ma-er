import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DIR = "/Game/VFX/DZ1"
MAP = DIR + "/L_DZ1_BulletImpact"

def bg_mat(name, rgb):
    p = DIR + "/Materials/" + name
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    m = AT.create_asset(name, DIR + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m

dark = bg_mat("M_BG_Dark", (0.02, 0.022, 0.026))
light = bg_mat("M_BG_Light", (0.62, 0.63, 0.65))
plate_dark = bg_mat("M_BG_PlateDark", (0.05, 0.055, 0.06))
plate_light = bg_mat("M_BG_PlateLight", (0.45, 0.46, 0.48))

if EAL.does_asset_exist(MAP):
    LES.load_level(MAP)
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(("BG_", "FX_", "Cam_", "PP_")):
            EAS.destroy_actor(a)
else:
    LES.new_level(MAP)

cube = unreal.load_asset("/Engine/BasicShapes/Cube")

def box(label, loc, scale, mat):
    a = EAS.spawn_actor_from_object(cube, unreal.Vector(*loc))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.static_mesh_component.set_material(0, mat)
    return a

box("BG_WallDark", (200, -150, 150), (0.1, 3.0, 3.5), dark)
box("BG_WallLight", (200, 150, 150), (0.1, 3.0, 3.5), light)
box("BG_FloorDark", (50, -150, -5), (4.0, 3.0, 0.1), plate_dark)
box("BG_FloorLight", (50, 150, -5), (4.0, 3.0, 0.1), plate_light)

ns_base = unreal.load_asset(DIR + "/NS_BulletImpact")
ns_heavy = unreal.load_asset(DIR + "/NS_BulletImpact_Heavy") if EAL.does_asset_exist(DIR + "/NS_BulletImpact_Heavy") else None

def fx(label, ns, y):
    if ns is None:
        return
    a = EAS.spawn_actor_from_object(ns, unreal.Vector(188, y, 70), unreal.Rotator(0, 90, 0))
    a.set_actor_label(label)
    a.niagara_component.set_auto_activate(True)

fx("FX_BulletImpact_Dark", ns_base, -185)
fx("FX_BulletImpact_Heavy_Dark", ns_heavy, -115)
fx("FX_BulletImpact_Light", ns_base, 115)
fx("FX_BulletImpact_Heavy_Light", ns_heavy, 185)

pp = EAS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_actor_label("PP_ManualExposure")
pp.set_editor_property("unbound", True)
st = pp.settings
st.set_editor_property("override_auto_exposure_method", True)
st.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
st.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
st.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
st.set_editor_property("override_auto_exposure_bias", True)
st.set_editor_property("auto_exposure_bias", 0.0)
pp.set_editor_property("settings", st)
cam = EAS.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(-260, 0, 90), unreal.Rotator(0, -3, 0))
cam.set_actor_label("Cam_Overview")
for lbl, y, yaw in [("Cam_Dark", -150, 45), ("Cam_Light", 150, -45)]:
    c2 = EAS.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(30, y - 158 if yaw > 0 else y + 158, 85), unreal.Rotator(0, -4, yaw))
    c2.set_actor_label(lbl)
    c2.camera_component.set_editor_property("field_of_view", 45.0)
LES.save_current_level()
print("level ok", [a.get_actor_label() for a in EAS.get_all_level_actors()])






