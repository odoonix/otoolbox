import json

from ...base import Resource
from ...environment import env
from ...constants import (
    PROCESS_SUCCESS,
    PROCESS_FAIL,
    PROCESS_WAR,
    PROCESS_EMPTY_MESSAGE,
)



def set_otoolbox_mcp(context: Resource):

    # Open odools.toml file and set odoo_path variable
    mcp_path = env.get_workspace_path(context.path)
    with open(mcp_path, "r", encoding="utf-8") as f:
        data = f.read()

    if data:
        mcp_config = json.loads(data)
    else:
        data = env.resource_string("addons/vscode/data/mcp.json")
        mcp_config = json.loads(data)

    
    # Ensure mcpServers exists
    mcp_servers = mcp_config.setdefault("mcpServers", {})

    # Add otoolbox MCP server if it does not exist
    mcp_servers.setdefault("otoolbox", {
        "type": "stdio",
        "command": "otoolbox-mcp",
        "args": []
    })


    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(
            mcp_config,
            f,
            indent=4,
            ensure_ascii=False
        )

    return PROCESS_SUCCESS, PROCESS_EMPTY_MESSAGE