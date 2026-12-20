import sys, time
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re_

cfg = re_.RemoteExecutionConfig()
cfg.multicast_bind_address = "127.0.0.1"
rex = re_.RemoteExecution(cfg)
rex.start()
try:
    deadline = time.time() + 8
    while not rex.remote_nodes and time.time() < deadline:
        time.sleep(0.2)
    if not rex.remote_nodes:
        print("NO NODE FOUND"); sys.exit(2)
    rex.open_command_connection(rex.remote_nodes[0]["node_id"])
    path = sys.argv[1]
    res = rex.run_command(path, unattended=True, exec_mode=re_.MODE_EXEC_FILE)
    for o in res.get("output", []):
        print(o.get("output", "").rstrip())
    print("SUCCESS" if res.get("success") else "FAILED: " + str(res.get("result")))
finally:
    rex.stop()
