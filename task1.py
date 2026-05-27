from pathlib import Path
import argparse
import shutil

parser = argparse.ArgumentParser(description="Copy a directory recursively")
parser.add_argument("src", help="Source directory")
parser.add_argument(
    "dst",
    nargs="?",
    default="dist",
    help="Destination directory (default: dist)",
)


def validate_paths(src: str, dst: str) -> tuple[Path, Path]:
    # Normalize paths: make them absolute and remove ".", ".."
    src_path = Path(src).resolve()
    dst_path = Path(dst).resolve()

    # Source must exist and be a directory
    if not src_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {src_path}")
    if not src_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {src_path}")
    # Destination must be a directory (create it if missing)
    dst_path.mkdir(parents=True, exist_ok=True)
    if not dst_path.is_dir():
        raise NotADirectoryError(f"Destination path is not a directory: {dst_path}")

    # Source and destination must not be the same
    if src_path == dst_path:
        raise ValueError(f"Source and destination are the same directory: {src_path}")

    # Prevent copying into a subdirectory of the source
    if dst_path.is_relative_to(src_path):
        raise ValueError(
            f"Destination cannot be inside source: {dst_path} is inside {src_path}"
        )

    return src_path, dst_path


def unique_target_path(dir_: Path, filename: str) -> Path:
    """
    Return a unique file path inside dir_.
    If filename already exists, append ' (1)', ' (2)', ... before extension.
    """
    base = Path(filename).stem
    suffix = Path(filename).suffix  # includes the dot, e.g. ".jpg"
    candidate = dir_ / filename

    i = 1
    while candidate.exists():
        candidate = dir_ / f"{base} ({i}){suffix}"
        i += 1

    return candidate


def copy_directory_tree(source_path: Path, destination_path: Path) -> None:
    try:
        entries = list(source_path.iterdir())
    except PermissionError as e:
        print(f"[SKIP DIR] {source_path} (permission): {e}")
        return
    except OSError as e:
        print(f"[SKIP DIR] {source_path} (os error): {e}")
        return

    for el in entries:
        if el.is_dir():
            copy_directory_tree(el, destination_path)
        elif el.is_file():
            extension = el.suffix.lower().lstrip(".") or "no_extension"
            ex_dir = destination_path / extension
            ex_dir.mkdir(parents=True, exist_ok=True)

            try:
                target = unique_target_path(ex_dir, el.name)
                shutil.copy2(el, target)
            except PermissionError as e:
                print(f"[SKIP] {el} (permission/in-use): {e}")
            except OSError as e:
                print(f"[SKIP] {el} (os error): {e}")


def main() -> None:
    try:
        args = parser.parse_args()
        src_path, dst_path = validate_paths(args.src, args.dst)
        copy_directory_tree(src_path, dst_path)
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
