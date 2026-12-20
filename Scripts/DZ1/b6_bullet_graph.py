import unreal, json
S = r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad"
BPR = "/Game/VFX/DZ1/Projectile/BP_Bullet.BP_Bullet"
def t(ts, name, **kw):
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets." + ts, name, json.dumps(kw), None)
    v = r.get_value_as_json_string()
    try: v = json.loads(json.loads(v))["returnValue"]
    except Exception: pass
    return {"ok": r.is_complete, "err": str(r.error), "v": v}
out = {}
out["var"] = t("BlueprintToolset", "AddObjectVariable", blueprint={"refPath": BPR}, variableName="ImpactEffect",
               objectClass={"refPath": "/Script/Niagara.NiagaraSystem"})
out["flags"] = t("BlueprintToolset", "SetVariableFlags", blueprint={"refPath": BPR}, variableName="ImpactEffect",
                 flags={"bExposeOnSpawn": True})
out["editable"] = t("BlueprintToolset", "SetVariableInstanceEditable", blueprint={"refPath": BPR}, variableName="ImpactEffect", bInstanceEditable=True)
out["compile0"] = t("BlueprintToolset", "CompileBlueprint", blueprint={"refPath": BPR})
dsl = open(S + r"\bp_bullet.dsl", encoding="utf-8").read()
out["write"] = t("BlueprintDslToolset", "Write", assetPath=BPR, dsl=dsl)
out["compile"] = t("BlueprintToolset", "CompileBlueprint", blueprint={"refPath": BPR})
# default impact effect so a bullet placed by hand also works
bp = unreal.load_asset("/Game/VFX/DZ1/Projectile/BP_Bullet")
cdo = unreal.get_default_object(bp.generated_class())
try:
    cdo.set_editor_property("ImpactEffect", unreal.load_asset("/Game/VFX/DZ1/NS_BulletImpact"))
except Exception as e:
    out["cdo_err"] = str(e)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
open(S + r"\b6_out.json", "w", encoding="utf-8").write(json.dumps(out, indent=1))
print("ok")
