# Adds MuzzleDark / MuzzleLight arrow components to BP_ImpactSpawner and moves the spawner in the level.
import unreal
EAL = unreal.EditorAssetLibrary
bp = unreal.load_asset("/Game/VFX/DZ1/BP_ImpactSpawner")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
names = {str(L.get_variable_name(L.get_data(h))): h for h in handles}
print("existing:", list(names))
root_h = names.get("DefaultSceneRoot", handles[0])
for nm, y in [("MuzzleDark", -150.0), ("MuzzleLight", 150.0)]:
    if nm in names:
        h = names[nm]
    else:
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root_h, new_class=unreal.ArrowComponent, blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text(nm))
    arrow = L.get_object(L.get_data(h))
    arrow.set_editor_property("relative_location", unreal.Vector(0, y, 0))
    arrow.set_editor_property("arrow_size", 1.5)
    arrow.set_editor_property("arrow_color", unreal.Color(r=255, g=150, b=40, a=255))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
EAL.save_loaded_asset(bp)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "BP_ImpactSpawner":
        a.set_actor_location(unreal.Vector(-250, 0, 100), False, False)
        a.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
        print("spawner moved")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
