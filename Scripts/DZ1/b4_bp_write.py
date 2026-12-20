import unreal, json
S = r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad"
BPR = "/Game/VFX/DZ1/BP_ImpactSpawner.BP_ImpactSpawner"
def t(ts, name, **kw):
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets." + ts, name, json.dumps(kw), None)
    v = r.get_value_as_json_string()
    try:
        v = json.loads(json.loads(v))["returnValue"]
    except Exception:
        pass
    return {"ok": r.is_complete, "err": str(r.error), "v": v}
dsl = open(S + r"\bp_spawner.dsl", encoding="utf-8").read()
out = {"write": t("BlueprintDslToolset", "Write", assetPath=BPR, dsl=dsl)}
if out["write"]["ok"]:
    out["compile"] = t("BlueprintToolset", "CompileBlueprint", blueprint={"refPath": BPR})
    unreal.EditorAssetLibrary.save_asset("/Game/VFX/DZ1/BP_ImpactSpawner")
open(S + r"\b4_write_out.json", "w", encoding="utf-8").write(json.dumps(out, indent=1))
print("ok")
