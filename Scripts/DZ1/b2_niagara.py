import unreal, json
exec(open(r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad\nt.py", encoding="utf-8").read())
CFG = json.load(open(r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad\cfg.json", encoding="utf-8-sig"))

DIR = "/Game/VFX/DZ1"
NAME = CFG["name"]
S = DIR + "/" + NAME + "." + NAME
TPL = "/Niagara/DefaultAssets/Templates/Emitters/%s.%s"
MAT = DIR + "/Materials/%s.%s"
PS, PU, EU = "ParticleSpawnScript", "ParticleUpdateScript", "EmitterUpdateScript"
log = []

def iv(struct, value):
    return {"struct": sref(struct), "value": value}

def setin(em, script, module, inp, data):
    try:
        tool("SetStackInputData", stackInputRef=ref(S, em, script, module, inp), inputData=data)
    except Exception as e:
        log.append("FAIL %s/%s/%s: %s" % (em, module, inp, str(e)[:300]))

def f(em, sc, mo, inp, v): setin(em, sc, mo, inp, iv("/Script/Niagara.NiagaraFloat", {"value": float(v)}))
def i(em, sc, mo, inp, v): setin(em, sc, mo, inp, iv("/Script/Niagara.NiagaraInt32", {"value": int(v)}))
def b(em, sc, mo, inp, v): setin(em, sc, mo, inp, iv("/Script/Niagara.NiagaraBool", {"value": -1 if v else 0}))
def col(em, sc, mo, inp, c): setin(em, sc, mo, inp, iv("/Script/CoreUObject.LinearColor", {"r": c[0], "g": c[1], "b": c[2], "a": c[3]}))
def v2(em, sc, mo, inp, x, y): setin(em, sc, mo, inp, iv("/Script/CoreUObject.Vector2f", {"x": x, "y": y}))
def v3(em, sc, mo, inp, x, y, z): setin(em, sc, mo, inp, iv("/Script/CoreUObject.Vector3f", {"x": x, "y": y, "z": z}))
def enum(em, sc, mo, inp, enum_path, name): setin(em, sc, mo, inp, iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum", {"enum": sref(enum_path), "enumName": name}))
def hlsl(em, sc, mo, inp, expr): setin(em, sc, mo, inp, iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression", {"hlslExpression": expr}))

def curve_json(keys):
    ks = [{"interpMode": "RCIM_Cubic", "tangentMode": "RCTM_Auto", "tangentWeightMode": "RCTWM_WeightedNone", "time": t, "value": v, "arriveTangent": 0, "arriveTangentWeight": 0, "leaveTangent": 0, "leaveTangentWeight": 0} for t, v in keys]
    return json.dumps({"Curve": {"keys": ks, "defaultValue": 3.4028234663852886e+38, "preInfinityExtrap": "RCCE_Constant", "postInfinityExtrap": "RCCE_Constant", "keyHandlesToIndices": {}}})

def float_curve(em, sc, mo, inp, keys):
    setin(em, sc, mo, inp, iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_DynamicInput", {"dynamicInputAsset": sref("/Niagara/DynamicInputs/ValueFromCurve/FloatFromCurve.FloatFromCurve")}))
    setin(em, sc, mo, (inp if isinstance(inp, list) else [inp]) + ["FloatCurve"],iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_DataInterface", {"propertyValues": curve_json(keys)}))

def size_curve(em, keys):
    setin(em, PU, "ScaleSpriteSize", ["Scale Factor"], iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_DynamicInput", {"dynamicInputAsset": sref("/Niagara/DynamicInputs/TypeConversions/Vector2DFromFloat.Vector2DFromFloat")}))
    chain = tool("GetDynamicInputChain", stackInputRef=ref(S, em, PU, "ScaleSpriteSize", ["Scale Factor"]))
    sub = [c["value"]["name"] for c in chain["value"].get("inputs", [])]
    first = sub[0] if sub else "Float"
    float_curve(em, PU, "ScaleSpriteSize", ["Scale Factor", first], keys)

def renderer(em, props):
    cur = tool("GetRendererData", rendererRef=ref(S, em, renderer=0))
    pv = json.loads(cur["propertyValues"])
    pv.update(props)
    try:
        tool("SetRendererData", rendererRef=ref(S, em, renderer=0), rendererData={"propertyValues": json.dumps(pv)})
    except Exception as e:
        log.append("FAIL renderer %s: %s" % (em, str(e)[:300]))

def common(em, L):
    enum(em, EU, "EmitterState", ["Loop Behavior"], "/Niagara/Enums/ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions", "ENiagara_EmitterStateOptions::NewEnumerator1")
    f(em, EU, "EmitterState", ["Loop Duration"], L["duration"])
    i(em, EU, "SpawnBurst_Instantaneous", ["Spawn Count"], L["count"])
    f(em, EU, "SpawnBurst_Instantaneous", ["Spawn Time"], L.get("delay", 0.0))
    f(em, PS, "InitializeParticle", ["Lifetime Min"], L["life"][0])
    f(em, PS, "InitializeParticle", ["Lifetime Max"], L["life"][1])
    col(em, PS, "InitializeParticle", ["Color"], L["color"])
    float_curve(em, PU, "ScaleColor", ["Scale Alpha"], L["alpha"])
    if "rgb_end" in L:
        e = L["rgb_end"]
        hlsl(em, PU, "ScaleColor", ["Scale RGB"], "lerp(float3(1,1,1), float3(%g,%g,%g), Particles.NormalizedAge)" % (e[0], e[1], e[2]))
    renderer(em, {"Material": sref(MAT % (L["mat"], L["mat"])), "SortMode": L.get("sort", "None")})

sub = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.NiagaraActor):
        EAS.destroy_actor(a)
if unreal.EditorAssetLibrary.does_asset_exist(DIR + "/" + NAME):
    sub.close_all_editors_for_asset(unreal.load_asset(DIR + "/" + NAME))
    unreal.EditorAssetLibrary.delete_asset(DIR + "/" + NAME)
tool("CreateNiagaraSystem", assetName=NAME, assetPath=DIR, templateSystem=sref("/Niagara/DefaultAssets/DefaultSystem.DefaultSystem"))
tool("RemoveEmitter", emitterRef=ref(S, "Fountain"))

for L in CFG["layers"]:
    em = L["name"]
    tool("AddEmitter", system=sref(S), templateEmitter=sref(TPL % (L["template"], L["template"])), emitterName=em)
    common(em, L)
    if L["template"] == "OmnidirectionalBurst":
        f(em, PS, "InitializeParticle", ["Uniform Sprite Size Min"], L["size"][0])
        f(em, PS, "InitializeParticle", ["Uniform Sprite Size Max"], L["size"][1])
        f(em, PS, "ShapeLocation", ["Sphere Radius"], L.get("radius", 1.0))
        f(em, PS, "AddVelocity", ["Velocity Speed", "Minimum"], L["speed"][0])
        f(em, PS, "AddVelocity", ["Velocity Speed", "Maximum"], L["speed"][1])
        v3(em, PU, "GravityForce", ["Gravity"], 0, 0, L.get("gravity", 0))
        f(em, PU, "Drag", ["Drag"], L.get("drag", 0))
        if "size_curve" in L:
            size_curve(em, L["size_curve"])
    else:
        v2(em, PS, "InitializeParticle", ["Sprite Size Min"], L["size"][0], L["size"][1])
        v2(em, PS, "InitializeParticle", ["Sprite Size Max"], L["size"][2], L["size"][3])
        f(em, PS, "AddVelocity", ["Velocity Speed", "Minimum"], L["speed"][0])
        f(em, PS, "AddVelocity", ["Velocity Speed", "Maximum"], L["speed"][1])
        f(em, PS, "AddVelocity", ["Cone Angle"], L.get("cone", 45))
        v3(em, PS, "AddVelocity", ["Cone Axis"], 0, 0, 1)
        f(em, PU, "ScaleSpriteSizeBySpeed", ["Velocity Threshold"], L.get("stretch_speed", 700))
        v3(em, PU, "GravityForce", ["Gravity"], 0, 0, L.get("gravity", -980))
        f(em, PU, "Drag", ["Drag"], L.get("drag", 0))
        if not L.get("stretch", True):
            tool("SetModuleEnabled", moduleRef=ref(S, em, PU, "ScaleSpriteSizeBySpeed"), bEnabled=False)
            renderer(em, {"Alignment": "Unaligned"})

sysobj = unreal.load_asset(DIR + "/" + NAME)
unreal.EditorAssetLibrary.save_loaded_asset(sysobj)
print("\n".join(log) if log else "no failures")
print(json.dumps(tool("GetSystemSummary", system=sref(S)))[:1500])


