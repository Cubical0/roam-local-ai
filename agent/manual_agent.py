
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import requests


# ==========================================
# CONFIGURATION
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent
WEBSITE_DIR = ROOT_DIR / "website"
SOURCE_DIR = WEBSITE_DIR / "src"
BACKUP_DIR = ROOT_DIR / "agent_backups"

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"

ALLOWED_EXTENSIONS = {".jsx", ".js", ".css"}


# ==========================================
# FILE SELECTION
# ==========================================

def get_selected_files():

    print("\nEnter the file paths the AI is allowed to modify.")
    print("Separate multiple paths with commas.")

    raw_paths = input("\nFiles: ").strip()

    if not raw_paths:
        raise ValueError("You must specify at least one file.")

    selected_files = []
    existing_files = set()

    for raw_path in raw_paths.split(","):

        relative_path = raw_path.strip()

        if not relative_path:
            continue

        target = (WEBSITE_DIR / relative_path).resolve()

        if not target.is_relative_to(SOURCE_DIR.resolve()):
            raise ValueError(
                "Files must be inside website/src."
            )

        if target.suffix not in ALLOWED_EXTENSIONS:
            raise ValueError(
                "Unsupported file type: " + relative_path
            )

        if relative_path in selected_files:
            continue

        if target.exists() and not target.is_file():
            raise ValueError("Path is not a file.")

        selected_files.append(relative_path)

        if target.exists():
            existing_files.add(relative_path)

    if not selected_files:
        raise ValueError("No valid file paths provided.")

    return selected_files, existing_files


# ==========================================
# READ PROJECT FILES
# ==========================================

def read_project_files(selected_files):

    project_files = {}

    for relative_path in selected_files:

        path = (WEBSITE_DIR / relative_path).resolve()

        if path.exists():

            project_files[relative_path] = path.read_text(
                encoding="utf-8"
            )

    return project_files


# ==========================================
# ASK AI
# ==========================================

def ask_ai(user_request, project_files, selected_files):

    system_prompt = """
You are a React source-code editor.

Modify the supplied React project files based on the user's request.

Return ONLY valid JSON in this exact format:

{
  "summary": "Short explanation of changes",
  "files": [
    {
      "path": "src/components/Hero.jsx",
      "content": "Complete updated source code"
    }
  ],
  "delete": [
    "src/components/Testimonials.jsx"
  ]
}

RULES:

1. Return complete source code for every changed file.
2. Only modify, create or delete files listed in ALLOWED FILE PATHS.
3. Never return any other file path.
4. Use the delete array only when the user explicitly requests deletion.
5. Never delete files just because they seem unnecessary.
6. Do not modify unrelated components.
7. Use valid React JSX and existing project conventions.
8. Use Tailwind CSS classes.
9. Check imports against supplied source files.
10. Only use valid lucide-react icons.
11. If deleting a component, update references to it in other allowed files.
12. If the request cannot be completed using the allowed files,
    explain why in the summary.
13. Do not include Markdown code fences.
14. Never return a file in both files and delete.
15. Return an empty array for files or delete when that operation
    is not required.
"""

    user_prompt = f"""
REQUEST:
{user_request}

ALLOWED FILE PATHS:
{json.dumps(selected_files)}

EXISTING SOURCE FILES:
{json.dumps(project_files, ensure_ascii=False)}

Some allowed files may not exist yet. You may create them if needed.

If the user explicitly requests deletion, use the delete array.

Return the required JSON with complete source code.
"""

    print("\nThinking with Llama 3.2...")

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
                "num_predict": 6000
            }
        },
        timeout=300
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    return json.loads(content)


# ==========================================
# VALIDATE AI RESPONSE
# ==========================================

def validate_changes(plan, selected_files):

    if not isinstance(plan, dict):
        raise ValueError("AI returned an invalid plan.")

    files = plan.get("files", [])
    delete = plan.get("delete", [])

    if not isinstance(files, list):
        raise ValueError("Invalid files array.")

    if not isinstance(delete, list):
        raise ValueError("Invalid delete array.")

    if not files and not delete:
        raise ValueError("AI returned no changes.")

    if len(files) + len(delete) > len(selected_files):
        raise ValueError("AI returned too many operations.")

    validated = []
    deleted = []
    used_paths = set()

    # Validate create/update operations

    for item in files:

        if not isinstance(item, dict):
            raise ValueError("Invalid file entry.")

        relative_path = item.get("path")
        content = item.get("content")

        if not isinstance(relative_path, str):
            raise ValueError("Invalid file path.")

        if relative_path not in selected_files:
            raise ValueError(
                "Unauthorized file: " + relative_path
            )

        if relative_path in used_paths:
            raise ValueError(
                "Duplicate operation: " + relative_path
            )

        if not isinstance(content, str):
            raise ValueError("Invalid file content.")

        target = (WEBSITE_DIR / relative_path).resolve()

        if not target.is_relative_to(SOURCE_DIR.resolve()):
            raise ValueError("Invalid source directory.")

        if target.suffix not in ALLOWED_EXTENSIONS:
            raise ValueError("Unsupported file type.")

        if len(content.encode("utf-8")) > 100_000:
            raise ValueError("Generated file is too large.")

        used_paths.add(relative_path)

        validated.append(
            (target, relative_path, content)
        )

    # Validate delete operations

    for relative_path in delete:

        if not isinstance(relative_path, str):
            raise ValueError("Invalid deletion path.")

        if relative_path not in selected_files:
            raise ValueError(
                "Unauthorized deletion: " + relative_path
            )

        if relative_path in used_paths:
            raise ValueError(
                "Cannot modify and delete the same file."
            )

        target = (WEBSITE_DIR / relative_path).resolve()

        if not target.is_relative_to(SOURCE_DIR.resolve()):
            raise ValueError("Invalid deletion directory.")

        if target.suffix not in ALLOWED_EXTENSIONS:
            raise ValueError("Unsupported deletion file type.")

        if not target.is_file():
            raise ValueError(
                "Cannot delete missing file: " + relative_path
            )

        used_paths.add(relative_path)

        deleted.append(
            (target, relative_path)
        )

    return validated, deleted


# ==========================================
# RESTORE CHANGES
# ==========================================

def restore_changes(backups, created_files):

    for target, backup_file in backups.items():

        if backup_file.exists():

            target.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(backup_file, target)

    for target in created_files:

        if target.exists():
            target.unlink()


# ==========================================
# APPLY CHANGES
# ==========================================

def apply_changes(changes, deleted):

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = BACKUP_DIR / timestamp

    backups = {}
    created_files = []

    all_paths = [
        (target, relative_path)
        for target, relative_path, content in changes
    ] + deleted

    # Back up every existing file first

    for target, relative_path in all_paths:

        if target.exists():

            backup_file = backup_path / relative_path

            backup_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(target, backup_file)

            backups[target] = backup_file

    # Track new files

    for target, relative_path, content in changes:

        if not target.exists():
            created_files.append(target)

    try:

        # Create/update files

        for target, relative_path, content in changes:

            target.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            target.write_text(
                content,
                encoding="utf-8"
            )

        # Delete files

        for target, relative_path in deleted:

            target.unlink()

    except Exception:

        restore_changes(
            backups,
            created_files
        )

        raise

    return backups, created_files, backup_path


# ==========================================
# BUILD VALIDATION
# ==========================================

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

    print("\nRolling back changes...")

    restore_changes(
        backups,
        created_files
    )

    print("Original files restored.")

    return False


# ==========================================
# MAIN
# ==========================================

def main():

    print("\n===================================")
    print("    ROAM LOCAL MANUAL AI EDITOR")
    print("===================================")

    user_request = input(
        "\nDescribe your change: "
    ).strip()

    if not user_request:

        print("Please enter a request.")

        return

    try:

        # Select allowed files

        selected_files, existing_files = get_selected_files()

        # Read selected files

        project_files = read_project_files(
            selected_files
        )

        print("\nAI is allowed to access:")

        for path in selected_files:

            status = (
                "existing"
                if path in existing_files
                else "new file"
            )

            print(f" - {path} ({status})")

        print(
            "\nTotal source characters:",
            sum(
                len(content)
                for content in project_files.values()
            )
        )

        # Generate AI plan

        plan = ask_ai(
            user_request,
            project_files,
            selected_files
        )

        # Validate operations

        changes, deleted = validate_changes(
            plan,
            selected_files
        )

        # Display proposal

        print("\nAI PROPOSED:")

        print(
            plan.get(
                "summary",
                "Website changes"
            )
        )

        print("\nFILES TO BE CREATED / UPDATED:")

        for _, relative_path, _ in changes:

            print(" -", relative_path)

        print("\nFILES TO BE DELETED:")

        for _, relative_path in deleted:

            print(" -", relative_path)

        if not changes and not deleted:

            print("\nNo changes proposed.")

            return

        # Explicit approval

        approval = input(
            "\nApply these changes? (y/n): "
        ).strip().lower()

        if approval != "y":

            print("Changes cancelled.")

            return

        # Apply operations

        backups, created_files, backup_path = apply_changes(
            changes,
            deleted
        )

        print("\nChanges applied successfully.")

        print("Backup location:", backup_path)

        # Validate website

        success = validate_build(
            backups,
            created_files
        )

        if success:

            print("\nYour website has been updated!")

            print(
                "Check your browser: http://localhost:5173/"
            )

        else:

            print(
                "\nChanges rolled back. Original website is safe."
            )

    except requests.exceptions.ConnectionError:

        print(
            "\nCannot connect to Ollama. Make sure it is running."
        )

    except requests.exceptions.RequestException as error:

        print("\nOllama request failed:", error)

    except (ValueError, json.JSONDecodeError) as error:

        print(
            "\nCould not process the request:",
            error
        )

    except Exception as error:

        print("\nSomething went wrong:", error)


if __name__ == "__main__":
    main()
