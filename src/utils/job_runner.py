"""Run tools with validation, optional dry-run, and unified error handling."""

import importlib
from utils.logger import setup_logger
from utils.tool_registry import TOOL_REGISTRY

logger = setup_logger()


def import_tool_module(registry_key: str):
    meta = TOOL_REGISTRY.get(registry_key)
    if not meta:
        raise ValueError(f"Unknown tool: {registry_key}")
    return importlib.import_module(meta["module"])


def validate_options(registry_key: str, options: dict) -> tuple[bool, str]:
    meta = TOOL_REGISTRY.get(registry_key, {})
    for field in meta.get("fields", []):
        if field.get("required") and not options.get(field["name"]):
            return False, f"Missing required field: {field['label']}"
    return True, ""


def run_tool(registry_key: str, options: dict, dry_run: bool = False) -> dict:
    ok, err = validate_options(registry_key, options)
    if not ok:
        return {"error": err}

    module = import_tool_module(registry_key)
    if not hasattr(module, "execute"):
        return {"error": f"Module {registry_key} has no execute()"}

    try:
        return module.execute(options, dry_run=dry_run) or {}
    except Exception as e:
        logger.exception(f"Tool {registry_key} failed")
        return {"error": str(e)}


def run_tool_interactive(registry_key: str):
    module = import_tool_module(registry_key)
    if hasattr(module, "get_options"):
        opts = module.get_options(interactive=True)
        if opts:
            return module.execute(opts)
    elif hasattr(module, "run"):
        return module.run()
    return {"error": "No run method"}
