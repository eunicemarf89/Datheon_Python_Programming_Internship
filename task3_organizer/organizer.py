"""Sort the files in a folder into category subfolders."""
import logging
import os
import shutil
from pathlib import Path

CATEGORIES = {
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx",
                  ".csv"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".java", ".c", ".cpp", ".js", ".html", ".css"},
}
LOG_FILE = Path(__file__).with_name("organizer.log")


def category_for(filename):
    """Return the folder name that suits this file."""
    extension = Path(filename).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def unique_path(path):
    """Add (1), (2)... so that no file is ever overwritten."""
    candidate = path
    number = 1
    while candidate.exists():
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def check_folder(folder):
    """Return a reason the folder is unsafe, or None if it is fine."""
    if not folder.is_dir():
        return "That folder does not exist."
    resolved = folder.resolve()
    if resolved in (Path.home().resolve(), Path(resolved.anchor)):
        return "Choose a smaller folder, not your home or whole drive."
    if (resolved / ".git").exists() or Path(__file__).parent == resolved:
        return "That is a project folder. I will not reorganise it."
    return None


def plan_moves(folder):
    """List (file, destination) pairs without moving anything."""
    moves = []
    with os.scandir(folder) as entries:
        for entry in entries:
            if not entry.is_file(follow_symlinks=False):
                continue
            if entry.name.startswith(".") or entry.name == "desktop.ini":
                continue
            target = folder / category_for(entry.name) / entry.name
            moves.append((Path(entry.path), target))
    return sorted(moves)


def move_files(moves):
    """Carry out the plan and return (moved, failed) counts."""
    moved = failed = 0
    for source, target in moves:
        try:
            target.parent.mkdir(exist_ok=True)
            final = unique_path(target)
            shutil.move(str(source), str(final))
            logging.info("Moved %s -> %s", source, final)
            moved += 1
        except OSError as error:  # includes PermissionError
            logging.error("Could not move %s: %s", source, error)
            failed += 1
    return moved, failed


def main():
    """Preview the changes, ask permission, then move."""
    logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    print("=== FILE ORGANIZER ===")
    try:
        text = input("Folder to organise: ").strip().strip('"')
        folder = Path(text).expanduser()
        problem = check_folder(folder) if text else "No folder typed."
        if problem:
            print(problem)
            return
        moves = plan_moves(folder)
        if not moves:
            print("Nothing to organise.")
            return
        for source, target in moves:
            print(f"  {source.name}  ->  {target.parent.name}/")
        if input("Move these files? (yes/no): ").strip().lower() != "yes":
            print("Nothing was changed.")
            return
        moved, failed = move_files(moves)
        print(f"Moved: {moved}   Failed: {failed}")
        print("Details are in", LOG_FILE.name)
    except OSError as error:
        print("Could not read the folder:", error)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")


if __name__ == "__main__":
    main()
