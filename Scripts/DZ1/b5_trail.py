# Builds the bullet trail: material M_FX_Ribbon + Niagara system NS_BulletTrail (one Ribbon emitter "Trail")
# and the bullet body material M_FX_BulletBody.
import unreal, json
exec(open(r"C:\Users\domag\AppData\Local\Temp\claude\s\479942588453\scratchpad\nt.py", encoding="utf-8").read())
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
AES = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
DIR = "/Game/VFX/DZ1/Projectile"
log = []

def fresh(name, cls, factory):
    p = DIR + "/" + name
    if EAL.does_asset_exist(p):
        AES.close_all_editors_for_asset(unreal.load_asset(p))
        EAL.delete_asset(p)
    return AT.create_asset(name, DIR, cls, factory)

# ---------- M_FX_Ribbon: additive, soft across the ribbon width (V), color/alpha from Niagara ----------
m = fresh("M_FX_Ribbon", unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property("used_with_niagara_ribbons", True)
m.set_editor_property("two_sided", True)
pc = MEL.create_material_expression(m, unreal.MaterialExpressionParticleColor, -700, -200)
uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1100, 100)
mask_v = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -900, 100)
mask_v.set_editor_property("r", False); mask_v.set_editor_property("g", True)
MEL.connect_material_expressions(uv, "", mask_v, "")
half = MEL.create_material_expression(m, unreal.MaterialExpressionSubtract, -720, 100)
half.set_editor_property("const_b", 0.5)
MEL.connect_material_expressions(mask_v, "", half, "A")
ab = MEL.create_material_expression(m, unreal.MaterialExpressionAbs, -560, 100)
MEL.connect_material_expressions(half, "", ab, "")
x2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -420, 100)
x2.set_editor_property("const_b", 2.0)
MEL.connect_material_expressions(ab, "", x2, "A")
inv = MEL.create_material_expression(m, unreal.MaterialExpressionOneMinus, -280, 100)
MEL.connect_material_expressions(x2, "", inv, "")
a_mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -280, -60)
MEL.connect_material_expressions(inv, "", a_mul, "A")
MEL.connect_material_expressions(pc, "A", a_mul, "B")
em = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -100, -150)
MEL.connect_material_expressions(pc, "RGB", em, "A")
MEL.connect_material_expressions(a_mul, "", em, "B")
MEL.connect_material_property(em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(m)
EAL.save_loaded_asset(m)

# ---------- M_FX_BulletBody: unlit energy-blue for the bullet mesh ----------
bm = fresh("M_FX_BulletBody", unreal.Material, unreal.MaterialFactoryNew())
bm.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
c = MEL.create_material_expression(bm, unreal.MaterialExpressionConstant3Vector, -300, 0)
c.set_editor_property("constant", unreal.LinearColor(1.2, 3.0, 8.0, 1.0))
MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(bm)
EAL.save_loaded_asset(bm)

# ---------- NS_BulletTrail ----------
NAME = "NS_BulletTrail"
S = DIR + "/" + NAME + "." + NAME
if EAL.does_asset_exist(DIR + "/" + NAME):
    AES.close_all_editors_for_asset(unreal.load_asset(DIR + "/" + NAME))
    EAL.delete_asset(DIR + "/" + NAME)
tool("CreateNiagaraSystem", assetName=NAME, assetPath=DIR, templateSystem=sref("/Niagara/DefaultAssets/DefaultSystem.DefaultSystem"))
tool("RemoveEmitter", emitterRef=ref(S, "Fountain"))
EM = "Trail"
tool("AddEmitter", system=sref(S), templateEmitter=sref("/Niagara/DefaultAssets/Templates/Emitters/Fountain.Fountain"), emitterName=EM)
PS, PU, EU = "ParticleSpawnScript", "ParticleUpdateScript", "EmitterUpdateScript"

def iv(struct, value): return {"struct": sref(struct), "value": value}
def setin(script, module, inp, data):
    try:
        tool("SetStackInputData", stackInputRef=ref(S, EM, script, module, inp), inputData=data)
    except Exception as e:
        log.append("FAIL %s/%s: %s" % (module, inp, str(e)[:300]))
def f(sc, mo, inp, v): setin(sc, mo, inp, iv("/Script/Niagara.NiagaraFloat", {"value": float(v)}))
def col(sc, mo, inp, c): setin(sc, mo, inp, iv("/Script/CoreUObject.LinearColor", {"r": c[0], "g": c[1], "b": c[2], "a": c[3]}))
def enum(sc, mo, inp, enum_path, name): setin(sc, mo, inp, iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum", {"enum": sref(enum_path), "enumName": name}))
def curve_json(keys):
    ks = [{"interpMode": "RCIM_Cubic", "tangentMode": "RCTM_Auto", "tangentWeightMode": "RCTWM_WeightedNone", "time": t, "value": v, "arriveTangent": 0, "arriveTangentWeight": 0, "leaveTangent": 0, "leaveTangentWeight": 0} for t, v in keys]
    return json.dumps({"Curve": {"keys": ks, "defaultValue": 3.4028234663852886e+38, "preInfinityExtrap": "RCCE_Constant", "postInfinityExtrap": "RCCE_Constant", "keyHandlesToIndices": {}}})
def float_curve(sc, mo, inp, keys):
    setin(sc, mo, inp, iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_DynamicInput", {"dynamicInputAsset": sref("/Niagara/DynamicInputs/ValueFromCurve/FloatFromCurve.FloatFromCurve")}))
    setin(sc, mo, inp + ["FloatCurve"], iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_DataInterface", {"propertyValues": curve_json(keys)}))

# remove what a trail does not need: particles stay where they were born (no velocity, no gravity)
for sc, mo in [(PS, "ShapeLocation"), (PS, "AddVelocity"), (PU, "GravityForce"), (PU, "Drag")]:
    try:
        tool("RemoveModule", moduleRef=ref(S, EM, sc, mo))
    except Exception as e:
        log.append("FAIL remove %s: %s" % (mo, str(e)[:200]))

ENUM_WIDTH = "/Niagara/Enums/Ribbons/ENiagara_UnsetDirectSet.ENiagara_UnsetDirectSet"
info = tool("UEnum_Info", toolset="NiagaraToolsets.NiagaraToolset_Info", enum=sref(ENUM_WIDTH))
log.append("enum: " + str(info)[:400])

f(EU, "SpawnRate", ["SpawnRate"], 400)                         # dense points -> smooth ribbon
f(PS, "InitializeParticle", ["Lifetime Min"], 0.06)            # tail length = bullet speed * lifetime
f(PS, "InitializeParticle", ["Lifetime Max"], 0.07)
col(PS, "InitializeParticle", ["Color"], [0.7, 1.8, 5.0, 1.0])  # energy blue, HDR for glow
float_curve(PU, "ScaleColor", ["Scale Alpha"], [(0.0, 1.0), (1.0, 0.0)])   # tail fades out
setin(PU, "ScaleColor", ["Scale RGB"], iv("/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression", {"hlslExpression": "lerp(float3(1,1,1), float3(0.25,0.45,1.0), Particles.NormalizedAge)"}))

# ribbon width: Direct Set
for cand in ["NewEnumerator1", "ENiagara_UnsetDirectSet::NewEnumerator1"]:
    before = len(log)
    enum(PS, "InitializeParticle", ["Ribbon Width Mode"], ENUM_WIDTH, "ENiagara_UnsetDirectSet::NewEnumerator1")
    break
f(PS, "InitializeParticle", ["Ribbon Width"], 2.5)

# renderer: sprite -> ribbon
tool("RemoveRenderer", rendererRef=ref(S, EM, renderer=0))
rr = tool("AddRenderer", newRendererLocation=ref(S, EM), rendererClass=sref("/Script/Niagara.NiagaraRibbonRendererProperties"))
cur = tool("GetRendererData", rendererRef=ref(S, EM, renderer=0))
pv = json.loads(cur["propertyValues"])
log.append("ribbon keys: " + ",".join(sorted(pv.keys()))[:1500])
pv["Material"] = sref(DIR + "/M_FX_Ribbon.M_FX_Ribbon")
try:
    tool("SetRendererData", rendererRef=ref(S, EM, renderer=0), rendererData={"propertyValues": json.dumps(pv)})
except Exception as e:
    log.append("FAIL renderer: " + str(e)[:300])

EAL.save_loaded_asset(unreal.load_asset(DIR + "/" + NAME))
try:
    log.append("compile: " + json.dumps(tool("GetSystemCompileState", system=sref(S)))[:600])
except Exception as e:
    log.append("compile state err " + str(e)[:200])
print("\n".join(log))
