#!/usr/bin/env python3
"""Check the caller templates under templates/ against this repository.

Nothing runs a template, so this script is what keeps them correct:

- every template calls reusable workflows of oleiade/ci, all at the same
  release tag;
- each called workflow exists here and is callable (workflow_call);
- every `with:` key is an input the workflow declares, with a value of the
  declared type, and every required input is given;
- no template passes secrets the workflow does not declare, nor
  `secrets: inherit`;
- every template sets top-level permissions and runs on pull requests;
- in repos.yml, every repository's `template` names a template directory,
  and the workflows that template calls are exactly the repository's
  `workflows` plus `planned`.

YAML is read through yq (preinstalled on GitHub-hosted Ubuntu runners), so the
script needs nothing beyond the Python standard library.

Usage: check-templates.py [repository root, default "."]
"""

import json
import pathlib
import re
import subprocess
import sys

USES = re.compile(r"^oleiade/ci/\.github/workflows/(?P<file>[^@/]+\.ya?ml)@(?P<ref>.+)$")
RELEASE = re.compile(r"^v\d+\.\d+\.\d+$")
EXPRESSION = re.compile(r"^\$\{\{.*\}\}$", re.DOTALL)
TYPES = {"string": str, "boolean": bool, "number": (int, float)}


def load(path):
    """Parse a YAML file into Python data, with YAML 1.2 keys ("on" stays "on")."""
    for command in (["yq", "-o=json", ".", str(path)], ["yq", ".", str(path)]):
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
        except (OSError, subprocess.CalledProcessError):
            continue
        return json.loads(result.stdout)
    raise SystemExit(f"cannot parse {path} with yq")


def main(root):
    root = pathlib.Path(root)
    errors = []
    refs = set()
    called_by_template = {}

    templates = sorted(root.glob("templates/*/*.yml"))
    if not templates:
        errors.append("no templates found under templates/*/*.yml")

    for path in templates:
        name = path.relative_to(root)
        doc = load(path) or {}
        triggers = doc.get("on") or {}
        if "pull_request" not in triggers:
            errors.append(f"{name}: does not run on pull_request")
        if "permissions" not in doc:
            errors.append(f"{name}: sets no top-level permissions")

        for job_id, job in (doc.get("jobs") or {}).items():
            where = f"{name}: job {job_id}"
            uses = job.get("uses")
            if uses is None:
                errors.append(f"{where}: templates only call reusable workflows")
                continue
            match = USES.match(uses)
            if not match:
                errors.append(f"{where}: {uses!r} is not an oleiade/ci reusable workflow")
                continue
            refs.add(match["ref"])
            workflow_file = match["file"]
            called_by_template.setdefault(path.parent.name, set()).add(workflow_file)

            workflow_path = root / ".github" / "workflows" / workflow_file
            if not workflow_path.is_file():
                errors.append(f"{where}: {workflow_file} does not exist")
                continue
            call = ((load(workflow_path) or {}).get("on") or {})
            if not isinstance(call, dict) or "workflow_call" not in call:
                errors.append(f"{where}: {workflow_file} is not a reusable workflow")
                continue
            call = call["workflow_call"] or {}
            inputs = call.get("inputs") or {}
            secrets = call.get("secrets") or {}

            given = job.get("with") or {}
            for key, value in given.items():
                if key not in inputs:
                    errors.append(f"{where}: {workflow_file} has no input {key!r}")
                    continue
                expected = TYPES.get(inputs[key].get("type"))
                is_expression = isinstance(value, str) and EXPRESSION.match(value)
                wrong_bool = expected is not bool and isinstance(value, bool)
                if expected and not is_expression and (wrong_bool or not isinstance(value, expected)):
                    errors.append(
                        f"{where}: input {key!r} expects a {inputs[key].get('type')}, got {value!r}"
                    )
            for key, spec in inputs.items():
                if (spec or {}).get("required") and key not in given:
                    errors.append(f"{where}: required input {key!r} is missing")

            passed = job.get("secrets")
            if passed == "inherit":
                errors.append(f"{where}: secrets: inherit; pass only declared secrets")
            elif passed:
                for key in passed:
                    if key not in secrets:
                        errors.append(f"{where}: {workflow_file} has no secret {key!r}")

    if len(refs) > 1:
        errors.append(f"templates call oleiade/ci at different refs: {sorted(refs)}")
    for ref in refs:
        if not RELEASE.match(ref):
            errors.append(f"templates must call a release tag vX.Y.Z, not {ref!r}")

    inventory = load(root / "repos.yml") or {}
    for repo, entry in (inventory.get("repositories") or {}).items():
        template = entry.get("template")
        if template is None:
            continue
        if template not in called_by_template:
            errors.append(f"repos.yml: {repo}: no template directory templates/{template}/")
            continue
        listed = set(entry.get("workflows") or []) | set(entry.get("planned") or [])
        called = called_by_template[template]
        if listed != called:
            errors.append(
                f"repos.yml: {repo}: workflows + planned {sorted(listed)} "
                f"differ from what templates/{template}/ calls {sorted(called)}"
            )

    for error in errors:
        print(f"::error::{error}")
    if errors:
        return 1
    print(f"{len(templates)} templates OK, calling oleiade/ci at {', '.join(sorted(refs))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
