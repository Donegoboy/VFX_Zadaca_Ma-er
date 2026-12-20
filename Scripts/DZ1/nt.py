import unreal, json, time

TS = "NiagaraToolsets.NiagaraToolset_System"

def _prop(o, n):
    v = getattr(o, n)
    return v() if callable(v) else v

def tool(name, toolset=TS, **kw):
    full = name
    r = unreal.ToolsetRegistry.execute_tool(toolset, name, json.dumps(kw), None)
    if not _prop(r, "is_complete"):
        raise RuntimeError("tool not complete (async): " + full)
    err = _prop(r, "error")
    if err and str(err).strip() not in ("", "None"):
        raise RuntimeError(full + " ERROR: " + str(err))
    v = r.get_value_as_json_string()
    try:
        while isinstance(v, str) and v:
            v = json.loads(v)
    except Exception:
        return v
    if isinstance(v, dict) and "returnValue" in v and len(v) == 1:
        return v["returnValue"]
    return v

def sref(path):
    return {"refPath": path}

def ref(system, emitter=None, script=None, module=None, inputs=None, renderer=-1):
    d = {"system": sref(system)}
    if emitter: d["emitterName"] = emitter
    if script: d["scriptName"] = script
    if module: d["moduleName"] = module
    if inputs: d["inputNameStack"] = inputs if isinstance(inputs, list) else [inputs]
    if renderer >= 0: d["rendererIndex"] = renderer
    return d
