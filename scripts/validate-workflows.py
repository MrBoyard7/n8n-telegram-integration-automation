#!/usr/bin/env python3
"""Validate n8n workflow JSON files for structural integrity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_TOP_LEVEL_KEYS = {"name", "nodes", "connections"}
REQUIRED_NODE_KEYS = {"id", "name", "type", "position"}


def validate_workflow(path: Path) -> list[str]:
    """Validate a single n8n workflow file. Returns list of error messages."""
    errors: list[str] = []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{path.name}: Invalid JSON - {exc}"]

    missing = REQUIRED_TOP_LEVEL_KEYS - set(data.keys())
    if missing:
        errors.append(f"{path.name}: Missing top-level keys: {missing}")

    nodes = data.get("nodes", [])
    if not nodes:
        errors.append(f"{path.name}: No nodes defined")
        return errors

    node_names: set[str] = set()
    for i, node in enumerate(nodes):
        node_missing = REQUIRED_NODE_KEYS - set(node.keys())
        if node_missing:
            errors.append(f"{path.name}: Node {i} missing keys: {node_missing}")

        name = node.get("name", "")
        if name in node_names:
            errors.append(f"{path.name}: Duplicate node name: {name}")
        node_names.add(name)

    connections = data.get("connections", {})
    for source_node, targets in connections.items():
        if source_node not in node_names:
            errors.append(f"{path.name}: Connection references unknown node: {source_node}")
        for output_group in targets.get("main", []):
            for conn in output_group:
                target = conn.get("node", "")
                if target and target not in node_names:
                    errors.append(f"{path.name}: Connection target not found: {target}")

    return errors


def main() -> None:
    workflows_dir = Path(__file__).parent.parent / "n8n" / "workflows"
    if not workflows_dir.exists():
        print(f"Workflows directory not found: {workflows_dir}")
        sys.exit(1)

    all_errors: list[str] = []
    workflow_files = list(workflows_dir.glob("*.json"))

    if not workflow_files:
        print("No workflow JSON files found.")
        sys.exit(1)

    for wf_path in workflow_files:
        errors = validate_workflow(wf_path)
        if errors:
            all_errors.extend(errors)
        else:
            print(f"[OK] {wf_path.name}")

    if all_errors:
        print("\nValidation errors:")
        for err in all_errors:
            print(f"  [ERROR] {err}")
        sys.exit(1)

    print(f"\nAll {len(workflow_files)} workflow(s) validated successfully.")


if __name__ == "__main__":
    main()
