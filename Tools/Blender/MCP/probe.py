import asyncio, sys, os, pathlib, tomllib
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def probe():
    cfg = tomllib.loads((pathlib.Path.home()/".codex/config.toml").read_text(encoding="utf-8-sig"))["mcp_servers"]["blender"]
    params = StdioServerParameters(command=cfg["command"],args=cfg["args"],env={**os.environ,**cfg["env"]})
    async with stdio_client(params) as streams, ClientSession(*streams) as s:
        await s.initialize()
        async def call(name, args):
            r = await asyncio.wait_for(s.call_tool(name,args),20)
            print(name,r.content[0].text[:450])
            assert not r.isError
            return r.content[0].text
        await call("execute_blender_code",{"code":"import bpy; bpy.context.scene.name='TenFeLocal'; print(bpy.app.version_string)"})
        assert "TenFeLocal" in await call("get_scene_info",{})
        await call("execute_blender_code",{"code":"import bpy; bpy.context.scene['tenfe_probe_done']=True; print('OK')"})
asyncio.run(probe())
