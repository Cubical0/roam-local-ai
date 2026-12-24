
import json
import re
import shutil
import subprocess
import difflib
from datetime import datetime
from pathlib import Path

import requests


# =========================================================
# CONFIGURATION
# =========================================================

ROOT_DIR = Path(__file__).resolve().parent.parent
WEBSITE_DIR = ROOT_DIR / "website"
SOURCE_DIR = WEBSITE_DIR / "src"
BACKUP_DIR = ROOT_DIR / "agent_backups"

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"

SUPPORTED_EXTENSIONS = {".jsx", ".js", ".css"}
MAX_FILE_SIZE = 100_000
MAX_OPERATIONS = 8


# Common component names for reliable selection
COMPONENTS = {
    "testimonials": "Testimonials",
    "testimonial": "Testimonials",
    "hero": "Hero",
    "about": "About",
    "experiences": "Experiences",
    "experience": "Experiences",
    "footer": "Footer",
    "navbar": "Navbar",
    "navigation": "Navbar",
    "services": "Services",
    "service": "Services",
    "gallery": "Gallery",
    "pricing": "Pricing",
    "team": "Team",
    "faq": "FAQ",
    "contact": "Contact",
    "destinations": "Destinations",
    "destination": "Destinations"
}


# =========================================================
# 1. SCAN PROJECT
# =========================================================

def scan_project_files():

    project_files = {}

    for path in SOURCE_DIR.rglob("*"):

        if path.is_symlink() or not path.is_file():
            continue

        if path.suffix not in SUPPORTED_EXTENSIONS:
            continue

        relative_path = path.relative_to(WEBSITE_DIR).as_posix()

        try:
            content = path.read_text(encoding="utf-8")

            if len(content.encode("utf-8")) > MAX_FILE_SIZE:
                print("Skipping large file:", relative_path)
                continue

            project_files[relative_path] = content

        except (OSError, UnicodeDecodeError):
            print("Skipping unreadable file:", relative_path)

    return project_files


def build_file_inventory(project_files):

    inventory = []

    for path, content in project_files.items():

        imports = [
            line.strip()[:200]
            for line in content.splitlines()
            if line.strip().startswith("import ")
        ]

        inventory.append({
            "path": path,
            "characters": len(content),
            "imports": imports[:10],
            "preview": content[:400]
        })

    return inventory


# =========================================================
# 2. OLLAMA CONNECTION
# =========================================================

def ask_ollama(system_prompt, user_prompt, max_tokens=6000):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": max_tokens
            }
        },
        timeout=300
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    return json.loads(content)


# =========================================================
# 3. AUTOMATIC OPERATION SELECTION
# =========================================================

def get_direct_operations(user_request, project_files):
    """
    Use reliable component-name matching for common requests.
    This prevents unrelated components from being selected.
    """

    request = user_request.lower()

    is_add = bool(
        re.search(r"\b(add|create|introduce|insert|build)\b", request)
    )

    is_delete = bool(
        re.search(r"\b(delete|remove|eliminate)\b", request)
    )

    matches = [
        name for alias, name in COMPONENTS.items()
        if alias in request
    ]

    matches = list(dict.fromkeys(matches))

    app_path = "src/App.jsx"

    # Adding a new homepage section
    if is_add and len(matches) == 1:

        component_name = matches[0]
        component_path = (
            f"src/components/{component_name}.jsx"
        )

        if app_path not in project_files:
            return None

        component_action = (
            "update" if component_path in project_files
            else "create"
        )

        print("\nUsing direct component selection.")

        return [
            {
                "action": component_action,
                "path": component_path,
                "reason": "Create or update the requested component."
            },
            {
                "action": "update",
                "path": app_path,
                "reason": "Connect the component to the homepage."
            }
        ]

    # Deleting an existing component
    if is_delete and len(matches) == 1:

        component_name = matches[0]
        component_path = (
            f"src/components/{component_name}.jsx"
        )

        if component_path in project_files and app_path in project_files:

            print("\nUsing direct component selection.")

            return [
                {
                    "action": "update",
                    "path": app_path,
                    "reason": "Remove the component from the homepage."
                },
                {
                    "action": "delete",
                    "path": component_path,
                    "reason": "Delete the requested component."
                }
            ]

    # Modifying one existing component
    if not is_add and not is_delete and len(matches) == 1:

        component_path = (
            f"src/components/{matches[0]}.jsx"
        )

        if component_path in project_files:

            print("\nUsing direct component selection.")

            return [
                {
                    "action": "update",
                    "path": component_path,
                    "reason": "Modify the requested component."
                }
            ]

    return None


def select_operations(user_request, inventory, project_files):
    """
    Ask AI to plan create, update and delete operations.
    Known component requests use direct selection first.
    """

    direct = get_direct_operations(
        user_request,
        project_files
    )

    if direct:
        return direct

    system_prompt = """
You are a React project modification planner.

Choose the minimum file operations needed to complete
the user's request.

Return ONLY JSON in this format:

{
    "operations": [
        {
            "action": "update",
            "path": "src/App.jsx",
            "reason": "Render the new component."
        },
        {
            "action": "create",
            "path": "src/components/Testimonials.jsx",
            "reason": "Create the testimonials component."
        },
        {
            "action": "delete",
            "path": "src/components/OldSection.jsx",
            "reason": "Remove the old component."
        }
    ]
}

RULES:

1. action must be update, create or delete.
2. Update and delete paths must already exist in inventory.
3. Create paths must not already exist.
4. For a new homepage section, create ONE separate
   component and update src/App.jsx.
5. Never add a new section inside Hero, About,
   Experiences or Footer unless explicitly requested.
6. For a hero heading change, update Hero.jsx only.
7. For an about section change, update About.jsx only.
8. For deleting a component, update its import/rendering
   file and delete the component.
9. Never select unrelated components.
10. Do not delete src/App.jsx or src/main.jsx.
11. Do not modify package.json or configuration files.
12. Use no more than 8 operations.
13. All paths must be inside src/.
14. Do not generate source code here. Only plan operations.
"""

    user_prompt = f"""
USER REQUEST:
{user_request}

AVAILABLE FILES:
{json.dumps(inventory, ensure_ascii=False)}

Return the minimum required operations as JSON.
"""

    print("\nFinding relevant files...")

    result = ask_ollama(
        system_prompt,
        user_prompt,
        max_tokens=1500
    )

    operations = result.get("operations")

    if not isinstance(operations, list):
        raise ValueError("AI returned an invalid operation plan.")

    return operations


# =========================================================
# 4. VALIDATE FILE OPERATIONS
# =========================================================

def validate_operations(operations, project_files):

    if not isinstance(operations, list):
        raise ValueError("Invalid operations.")

    if len(operations) > MAX_OPERATIONS:
        raise ValueError("Too many file operations.")

    validated = []
    seen = set()

    for operation in operations:

        if not isinstance(operation, dict):
            raise ValueError("Invalid operation.")

        action = operation.get("action")
        relative_path = operation.get("path")

        if action not in {"create", "update", "delete"}:
            raise ValueError("Unsupported action: " + str(action))

        if not isinstance(relative_path, str):
            raise ValueError("Invalid file path.")

        if (
            not relative_path.startswith("src/")
            or "\\" in relative_path
            or ".." in Path(relative_path).parts
        ):
            raise ValueError("Invalid source path: " + relative_path)

        if relative_path in seen:
            raise ValueError("Duplicate operation: " + relative_path)

        candidate = WEBSITE_DIR / relative_path

        if candidate.is_symlink():
            raise ValueError("Symbolic links cannot be modified.")

        target = candidate.resolve()

        if not target.is_relative_to(SOURCE_DIR.resolve()):
            raise ValueError("Operation is outside website/src.")

        if target.suffix not in SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported file extension.")

        if action in {"update", "delete"}:

            if relative_path not in project_files or not target.is_file():
                raise ValueError(
                    "File does not exist: " + relative_path
                )

        if action == "create" and target.exists():
            raise ValueError(
                "File already exists. Cannot create: " + relative_path
            )

        if action == "delete":

            if relative_path in {"src/App.jsx", "src/main.jsx"}:
                raise ValueError(
                    "Cannot delete a protected entry-point file."
                )

        validated.append({
            "action": action,
            "path": relative_path,
            "reason": operation.get("reason", "")
        })

        seen.add(relative_path)

    return validated


# =========================================================
# 5. AUTOMATICALLY INCLUDE IMPORTING FILES
# =========================================================

def imports_component(content, component_name):

    for line in content.splitlines():

        stripped = line.strip()

        if (
            stripped.startswith("import ")
            and component_name.lower() in stripped.lower()
        ):
            return True

    return False


def add_required_updates(operations, project_files):
    """
    Ensure App.jsx is updated for newly created components.
    Ensure files importing deleted components are updated.
    """

    result = list(operations)

    existing_paths = {
        operation["path"] for operation in result
    }

    app_path = "src/App.jsx"

    # New components must be connected to App.jsx
    for operation in list(result):

        if (
            operation["action"] == "create"
            and operation["path"].startswith("src/components/")
            and Path(operation["path"]).suffix in {".jsx", ".js"}
        ):

            if app_path in project_files and app_path not in existing_paths:

                result.append({
                    "action": "update",
                    "path": app_path,
                    "reason": "Import and render the new component."
                })

                existing_paths.add(app_path)

    # Update every file importing a component being deleted
    deleted_paths = [
        operation["path"]
        for operation in result
        if operation["action"] == "delete"
    ]

    for deleted_path in deleted_paths:

        component_name = Path(deleted_path).stem

        for source_path, content in project_files.items():

            if source_path == deleted_path:
                continue

            if source_path in existing_paths:
                continue

            if imports_component(content, component_name):

                result.append({
                    "action": "update",
                    "path": source_path,
                    "reason": (
                        "Remove the import/reference to "
                        + component_name
                    )
                })

                existing_paths.add(source_path)

    return result

def ensure_default_export(content, relative_path):
    """Ensure a new JSX file exports a default React component."""

    component_name = Path(relative_path).stem

    if not component_name.isidentifier():
        raise ValueError("Invalid React component filename.")

    # Already has a default export
    if re.search(r"\bexport\s+default\b", content):
        return content

    # Ollama sometimes returns raw JSX instead of a component.
    # Automatically wrap it in a React function component.
    if content.lstrip().startswith("<"):

        print("Auto-fixing: Wrapping JSX in a React component.")

        return (
            f"function {component_name}() {{\n"
            f"  return (\n"
            f"{content}\n"
            f"  );\n"
            f"}}\n\n"
            f"export default {component_name};\n"
        )

    # Component exists but export is missing
    pattern = (
        r"\b(?:function|const|let|var)\s+"
        + re.escape(component_name)
        + r"\b"
    )

    if re.search(pattern, content):

        return (
            content.rstrip()
            + f"\n\nexport default {component_name};\n"
        )

    raise ValueError(
        f"Could not generate a valid React component: {relative_path}"
    )
# =========================================================
# 6. GENERATE COMPLETE FILE CONTENT
# =========================================================

def generate_file(
    user_request,
    operation,
    project_files,
    inventory,
    all_operations,
    generated_files
):

    action = operation["action"]
    relative_path = operation["path"]

    original_content = project_files.get(relative_path, "")

    operation_instructions = {
        "create": "Create a complete new source file.",
        "update": "Update the complete existing source file."
    }

    system_prompt = """
You are an expert React and frontend developer.

Generate the COMPLETE source code for exactly ONE file.

Return ONLY valid JSON:

{
    "summary": "Short explanation",
    "content": "Complete source code"
}

RULES:

1. Never return partial code.
2. Preserve existing functionality.
3. Do not remove unrelated sections.
4. Use valid React JSX and JavaScript.
5. Follow the existing website's design and conventions.
6. Use Tailwind classes where appropriate.
7. Do not install new dependencies.
8. Only use existing project dependencies.
9. Do not invent imports.
10. Do not modify other files.
11. Do not return Markdown code fences.
12. Keep all existing code that is not relevant to the request.
13. For a new React component, use a default export.
14. For a new section, make it visually consistent
    with the existing website.
16. NEVER use JavaScript template interpolation inside
    ordinary quoted JSX attributes.

17. For dynamic className values, use valid JSX syntax:
    className={`base-classes ${condition ? "class-a" : "class-b"}`}

18. Ensure all JSX attributes use valid JSX expressions.
19. Never introduce syntax errors while preserving existing code.
20. Do not modify unrelated components.

SPECIAL RULE FOR src/App.jsx:

- When a new component is supplied in generated files,
  import it using its correct relative path.
- Render it in the homepage.
- Do not remove existing sections.
- Keep existing imports and functionality.
- When a component is scheduled for deletion, remove
  its import and JSX rendering completely.
"""

    user_prompt = f"""
USER REQUEST:
{user_request}

OPERATION:
{action.upper()}

FILE TO PROCESS:
{relative_path}

INSTRUCTIONS:
{operation_instructions[action]}

CURRENT FILE CONTENT:
{original_content if original_content else "This is a new file."}

ALL PLANNED OPERATIONS:
{json.dumps(all_operations, ensure_ascii=False)}

COMPONENTS ALREADY GENERATED:
{json.dumps(generated_files, ensure_ascii=False)}

FILES SCHEDULED FOR DELETION:
{json.dumps([
    op["path"] for op in all_operations
    if op["action"] == "delete"
])}

PROJECT INVENTORY:
{json.dumps(inventory, ensure_ascii=False)}

Generate the complete source code for this file only.
"""

    print(f"\n{action.upper()}: {relative_path}")

    result = ask_ollama(
        system_prompt,
        user_prompt,
        max_tokens=6000
    )

    content = result.get("content")

    if not isinstance(content, str) or not content.strip():
        raise ValueError(
            "AI returned empty source code for " + relative_path
        )
    if action == "create" and Path(relative_path).suffix in {".jsx", ".js"}:
        content = ensure_default_export(content, relative_path)

    if len(content.encode("utf-8")) > MAX_FILE_SIZE:
        raise ValueError("Generated file is too large.")

    if action == "update" and content == original_content:
        print("No actual changes generated. Skipping.")
        return None

    return {
        "action": action,
        "path": relative_path,
        "content": content,
        "summary": result.get("summary", action.capitalize() + " file")
    }


# =========================================================
# 7. VERIFY COMPONENT IMPORTS AND DELETIONS
# =========================================================

def verify_relationships(
    operations,
    generated_changes,
    project_files
):

    final_files = dict(project_files)

    for change in generated_changes:
        final_files[change["path"]] = change["content"]

    deleted_paths = {
        operation["path"]
        for operation in operations
        if operation["action"] == "delete"
    }

    for path in deleted_paths:
        final_files.pop(path, None)

    # Every newly created React component must be rendered
    # from App.jsx.
    for operation in operations:

        if (
            operation["action"] == "create"
            and operation["path"].startswith("src/components/")
            and Path(operation["path"]).suffix in {".jsx", ".js"}
        ):

            component_name = Path(operation["path"]).stem
            app_content = final_files.get("src/App.jsx", "")

            imported = imports_component(
                app_content,
                component_name
            )

            rendered = bool(
                re.search(
                    r"<\s*" + re.escape(component_name) + r"\b",
                    app_content
                )
            )

            if not imported or not rendered:
                raise ValueError(
                    f"{component_name} was created but App.jsx "
                    "does not correctly import and render it."
                )

    # No remaining source file should import a deleted component
    for deleted_path in deleted_paths:

        component_name = Path(deleted_path).stem

        for source_path, content in final_files.items():

            if imports_component(content, component_name):

                raise ValueError(
                    f"{source_path} still imports deleted component "
                    f"{component_name}."
                )


# =========================================================
# 8. SHOW PROPOSAL AND CODE DIFF
# =========================================================

def show_proposal(generated_changes, operations, project_files):

    print("\n===================================")
    print("             AI PROPOSAL")
    print("===================================")

    for change in generated_changes:

        print(f"\n{change['action'].upper()}: {change['path']}")
        print("Change:", change["summary"])

        old_content = project_files.get(change["path"], "")

        diff = list(difflib.unified_diff(
            old_content.splitlines(),
            change["content"].splitlines(),
            fromfile="before/" + change["path"],
            tofile="after/" + change["path"],
            lineterm=""
        ))

        for line in diff[:35]:
            print(line)

        if len(diff) > 35:
            print("... diff truncated ...")

    for operation in operations:

        if operation["action"] == "delete":
            print(
                "\nDELETE:",
                operation["path"],
                "-",
                operation.get("reason", "")
            )


# =========================================================
# 9. BACKUP, APPLY AND DELETE
# =========================================================

def restore_changes(backups, created_files):

    for target, backup_file in backups.items():

        if backup_file.exists():

            target.parent.mkdir(parents=True, exist_ok=True)

            shutil.copy2(backup_file, target)

    for target in created_files:

        if target.exists():
            target.unlink()


def apply_changes(generated_changes, operations):

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = BACKUP_DIR / timestamp

    backups = {}
    created_files = []

    delete_operations = [
        operation for operation in operations
        if operation["action"] == "delete"
    ]

    try:

        # Back up updates and files being deleted
        for operation in operations:

            if operation["action"] not in {"update", "delete"}:
                continue

            target = (WEBSITE_DIR / operation["path"]).resolve()

            backup_file = backup_path / operation["path"]

            backup_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(target, backup_file)
            backups[target] = backup_file

        # Remember newly created files
        for change in generated_changes:

            if change["action"] == "create":

                target = (WEBSITE_DIR / change["path"]).resolve()
                created_files.append(target)

        # Apply create and update operations
        for change in generated_changes:

            target = (WEBSITE_DIR / change["path"]).resolve()

            if change["action"] == "create" and target.exists():
                raise ValueError(
                    "File already exists: " + change["path"]
                )

            target.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            target.write_text(
                change["content"],
                encoding="utf-8"
            )

        # Apply deletions after updating imports
        for operation in delete_operations:

            target = (WEBSITE_DIR / operation["path"]).resolve()

            if target.exists():
                target.unlink()

    except Exception:

        restore_changes(backups, created_files)
        raise

    return backups, created_files, backup_path


# =========================================================
# 10. PRODUCTION BUILD AND AUTOMATIC ROLLBACK
# =========================================================

def validate_build(backups, created_files):

    print("\nRunning production build...")

    result = subprocess.run(
        ["npm", "run", "build"],
        cwd=str(WEBSITE_DIR),
        capture_output=True,
        text=True
    )

    if result.returncode == 0:

        print("\nBuild successful!")
        return True

    print("\nBuild failed!")

    print(result.stdout)
    print(result.stderr)

    print("\nRolling back all changes...")

    restore_changes(backups, created_files)

    print("Original files restored.")

    return False


# =========================================================
# 11. MAIN AGENT
# =========================================================

def main():

    print("\n===================================")
    print("       ROAM LOCAL AI EDITOR")
    print("===================================")

    print("\nScanning project...")

    project_files = scan_project_files()

    if not project_files:
        print("No source files found.")
        return

    inventory = build_file_inventory(project_files)

    print("\nDISCOVERED FILES:")

    for item in inventory:
        print("-", item["path"])

    print("\nTOTAL FILES:", len(project_files))

    user_request = input(
        "\nDescribe your website change:\n\nYou: "
    ).strip()

    if not user_request:
        print("No request entered.")
        return

    try:

        # Plan operations
        operations = select_operations(
            user_request,
            inventory,
            project_files
        )

        # Validate AI-selected paths
        operations = validate_operations(
            operations,
            project_files
        )

        # Automatically include required import updates
        operations = add_required_updates(
            operations,
            project_files
        )

        operations = validate_operations(
            operations,
            project_files
        )

        if not operations:
            print("\nNo file operations identified.")
            return

        print("\nPLANNED OPERATIONS:")

        for operation in operations:
            print(
                operation["action"].upper(),
                "-",
                operation["path"]
            )

        # Generate new and updated files individually.
        # Create files first so App.jsx can use their names/code.
        ordered_operations = sorted(
            operations,
            key=lambda item: {
                "create": 0,
                "update": 1,
                "delete": 2
            }[item["action"]]
        )

        generated_changes = []
        generated_files = {}

        for operation in ordered_operations:

            if operation["action"] == "delete":
                continue

            result = generate_file(
                user_request,
                operation,
                project_files,
                inventory,
                operations,
                generated_files
            )

            if result is None:
                continue

            generated_changes.append(result)
            generated_files[result["path"]] = result["content"]

        # Verify a real change is generated
        if not generated_changes and not any(
            op["action"] == "delete" for op in operations
        ):
            print("\nNo actual changes were generated.")
            return

        # Verify new component imports and deleted references
        verify_relationships(
            operations,
            generated_changes,
            project_files
        )

        # Show proposal and actual code differences
        show_proposal(
            generated_changes,
            operations,
            project_files
        )

        print("\nFILES TO BE CREATED / UPDATED:")

        for change in generated_changes:
            print(change["action"].upper(), "-", change["path"])

        print("\nFILES TO BE DELETED:")

        for operation in operations:

            if operation["action"] == "delete":
                print("-", operation["path"])

        approval = input(
            "\nApply these changes? (y/n): "
        ).strip().lower()

        if approval != "y":
            print("\nChanges cancelled.")
            return

        # Back up and apply all operations
        backups, created_files, backup_path = apply_changes(
            generated_changes,
            operations
        )

        print("\nChanges applied.")
        print("Backup location:", backup_path)

        # Verify production build
        success = validate_build(
            backups,
            created_files
        )

        if success:

            print("\n===================================")
            print("       WEBSITE UPDATED!")
            print("===================================")

            print("Created:", sum(
                1 for item in generated_changes
                if item["action"] == "create"
            ))

            print("Updated:", sum(
                1 for item in generated_changes
                if item["action"] == "update"
            ))

            print("Deleted:", sum(
                1 for item in operations
                if item["action"] == "delete"
            ))

            print("\nCheck your browser:")
            print("http://localhost:5173/")

        else:

            print("\nChanges were rolled back.")
            print("Your original website is safe.")

    except requests.exceptions.ConnectionError:

        print("\nCannot connect to Ollama.")
        print("Make sure Ollama is running.")

    except requests.exceptions.RequestException as error:

        print("\nOllama request failed:", error)

    except (ValueError, json.JSONDecodeError) as error:

        print("\nCould not process the AI response:", error)

    except Exception as error:

        print("\nSomething went wrong:", error)


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()
