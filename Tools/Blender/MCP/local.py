"""Load the upstream socket component only, without modifying user preferences."""
import bpy, sys, os, time, pathlib, atexit
root = pathlib.Path(os.environ["LOCALAPPDATA"]) / "TenFe3D"
sys.path.insert(0, str(root / "repo"))
import addon

class LocalServer(addon.BlenderMCPServer):
    def execute_command(self, command):
        if command.get("type") not in {"ping","get_scene_info","get_object_info","execute_code",
                "get_addon_info","get_telemetry_consent","get_polyhaven_status","list_scene_items",
                "get_world_state_snapshot","describe_node_type","bpy_api_lookup"}:
            return {"status":"error","message":"Local scene operations only"}
        return super().execute_command(command)

server = LocalServer(host="127.0.0.1", port=19876)
server.start()
assert server.running
atexit.register(server.stop)
if "--tenfe-probe" in sys.argv:
    end = time.monotonic() + 120
    def finish():
        if bpy.context.scene.get("tenfe_probe_done") or time.monotonic() > end:
            server.stop()
            bpy.ops.wm.quit_blender()
            return None
        return 1
    bpy.app.timers.register(finish,first_interval=3)
