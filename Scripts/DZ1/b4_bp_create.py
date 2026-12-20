import unreal, json
S = r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad"
BP = "/Game/VFX/DZ1/BP_ImpactSpawner"
BPR = BP + ".BP_ImpactSpawner"
def t(ts, name, **kw):
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets." + ts, name, json.dumps(kw), None)
    v = r.get_value_as_json_string()
    try:
        v = json.loads(json.loads(v))["returnValue"]
    except Exception:
        pass
    return {"ok": r.is_complete, "err": str(r.error), "v": v}
out = {}
if not unreal.EditorAssetLibrary.does_asset_exist(BP):
    out["create"] = t("BlueprintToolset", "Create", folderPath="/Game/VFX/DZ1", assetName="BP_ImpactSpawner",
                      assetType={"refPath": "/Script/Engine.Actor"})
out["fn"] = t("BlueprintToolset", "AddFunctionGraph", blueprint={"refPath": BPR}, graphName="FireImpact")
for q in ["SpawnSystemAtLocation", "LineTraceSingle", "GetPlayerCameraManager", "GetCameraLocation",
          "GetCameraRotation", "GetForwardVector", "MakeRotFromZ", "BreakHitResult", "EnableInput",
          "GetPlayerController", "PrintString"]:
    out["ref_" + q] = t("BlueprintDslToolset", "FindNodeReferences", assetPath=BPR, query=q)
open(S + r"\b4_out.json", "w", encoding="utf-8").write(json.dumps(out, indent=1))
print("done")
