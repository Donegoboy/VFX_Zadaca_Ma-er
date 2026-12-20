import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("level:", world.get_name())
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("BP_ImpactSpawner", "PlayerStart_DZ1") or isinstance(a, unreal.PlayerStart):
        print("removing", a.get_actor_label())
        eas.destroy_actor(a)
cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/VFX/DZ1/BP_ImpactSpawner")
sp = eas.spawn_actor_from_class(cls, unreal.Vector(-200, 0, 20), unreal.Rotator(0, 0, 0))
sp.set_actor_label("BP_ImpactSpawner")
ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-260, 0, 90), unreal.Rotator(0, 0, 0))
ps.set_actor_label("PlayerStart_DZ1")
ws = world.get_world_settings()
print("gamemode override:", ws.get_editor_property("default_game_mode"))
les.save_current_level()
print("placed")
