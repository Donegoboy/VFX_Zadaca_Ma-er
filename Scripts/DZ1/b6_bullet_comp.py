# Creates BP_Bullet with components: Collision (Sphere, root) > BulletMesh, Trail (Niagara) + ProjectileMovement
import unreal, json
EAL = unreal.EditorAssetLibrary
DIR = "/Game/VFX/DZ1/Projectile"
BP = DIR + "/BP_Bullet"
BPR = BP + ".BP_Bullet"
log = []
def t(ts, name, **kw):
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets." + ts, name, json.dumps(kw), None)
    v = r.get_value_as_json_string()
    try: v = json.loads(json.loads(v))["returnValue"]
    except Exception: pass
    return {"ok": r.is_complete, "err": str(r.error), "v": v}

if EAL.does_asset_exist(BP):
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(unreal.load_asset(BP))
    EAL.delete_asset(BP)
log.append(str(t("BlueprintToolset", "Create", folderPath=DIR, assetName="BP_Bullet", assetType={"refPath": "/Script/Engine.Actor"})))
bp = unreal.load_asset(BP)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
def name_of(h):
    return str(L.get_variable_name(L.get_data(h)))
log.append("initial: " + ", ".join(name_of(h) for h in handles))
actor_h = handles[0]
root_h = handles[1] if len(handles) > 1 else handles[0]

def add(cls, parent, name):
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp))
    if fail and str(fail):
        log.append("add fail %s: %s" % (name, fail))
    sds.rename_subobject(h, unreal.Text(name))
    return h

col_h = add(unreal.SphereComponent, root_h, "Collision")
# make Collision the root (ProjectileMovement moves and sweeps the root component), then drop DefaultSceneRoot
log.append("make root: %s" % sds.make_new_scene_root(actor_h, col_h, bp))
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
for h in handles:
    if name_of(h) == "DefaultSceneRoot":
        log.append("deleted: %s" % sds.delete_subobject(actor_h, h, bp))
mesh_h = add(unreal.StaticMeshComponent, col_h, "BulletMesh")
trail_h = add(unreal.NiagaraComponent, col_h, "Trail")
pm_h = add(unreal.ProjectileMovementComponent, actor_h, "ProjectileMovement")

handles = sds.k2_gather_subobject_data_for_blueprint(bp)
log.append("after: " + ", ".join(name_of(h) for h in handles))
def obj(h): return L.get_object(L.get_data(h))

col = obj(col_h)
col.set_editor_property("sphere_radius", 2.0)
col.set_collision_profile_name("Custom")
col.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
col.set_collision_object_type(unreal.CollisionChannel.ECC_WORLD_DYNAMIC)
col.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
col.set_collision_response_to_channel(unreal.CollisionChannel.ECC_WORLD_STATIC, unreal.CollisionResponseType.ECR_BLOCK)

mesh = obj(mesh_h)
mesh.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Sphere"))
mesh.set_editor_property("relative_scale3d", unreal.Vector(0.14, 0.03, 0.03))   # 14 x 3 cm slug, long along X
mesh.set_material(0, unreal.load_asset(DIR + "/M_FX_BulletBody"))
mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
mesh.set_editor_property("cast_shadow", False)

trail = obj(trail_h)
trail.set_editor_property("asset", unreal.load_asset(DIR + "/NS_BulletTrail"))

pm = obj(pm_h)
pm.set_editor_property("initial_speed", 3500.0)
pm.set_editor_property("max_speed", 3500.0)
pm.set_editor_property("projectile_gravity_scale", 0.0)
pm.set_editor_property("rotation_follows_velocity", True)
pm.set_editor_property("should_bounce", False)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
EAL.save_loaded_asset(bp)
act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(bp.generated_class(), unreal.Vector(0,0,-5000))
log.append('root: %s' % act.get_editor_property('root_component').get_name())
unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(act)
print("\n".join(log))
