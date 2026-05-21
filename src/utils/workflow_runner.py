"""Execute multi-step workflow presets."""

from utils.config_loader import load_workflow
from utils.job_runner import run_tool
from utils.ui_helpers import confirm, print_banner, print_summary


def run_workflow(name: str, shared_options: dict | None = None, dry_run: bool = False) -> dict:
    wf = load_workflow(name)
    if not wf:
        return {"error": f"Workflow not found: {name}"}

    print_banner(f"Workflow: {wf.get('title', name)}")
    print(wf.get("description", ""))

    steps = wf.get("steps", [])
    if not steps:
        return {"error": "Workflow has no steps"}

    if not dry_run and not confirm(f"Run {len(steps)} step(s)?"):
        return {"cancelled": True}

    results = []
    context = dict(shared_options or {})

    for i, step in enumerate(steps, 1):
        tool_key = step["tool"]
        opts = {**context, **step.get("options", {})}
        print(f"\n--- Step {i}/{len(steps)}: {tool_key} ---")
        result = run_tool(tool_key, opts, dry_run=dry_run)
        results.append({"tool": tool_key, "result": result})
        if result.get("error"):
            print(f"❌ Step failed: {result['error']}")
            break
        if "output_folder" in opts:
            context["input_folder"] = opts["output_folder"]

    print_summary({"Steps completed": len(results), "Workflow": name})
    return {"workflow": name, "steps": results}
