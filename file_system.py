import os
import sys
import shutil
from typing import List, Optional

ALLOWED_DIRS: List[str] = [
    os.path.abspath("/home/daniel/Storage/Dev"),
]


def is_allowed(path: str) -> bool:
    """Check if the given path is within the allowed directories."""
    abs_path = os.path.abspath(path)
    return any(abs_path.startswith(d) for d in ALLOWED_DIRS)


def list_allowed_directories() -> List[str]:
    """List all allowed directories recursively (similar to 'ls -R')."""
    entries = []
    for base_dir in ALLOWED_DIRS:
        for root, dirs, files in os.walk(base_dir):
            entries.append(root)
            for d in dirs:
                entries.append(os.path.join(root, d))
            for f in files:
                entries.append(os.path.join(root, f))
    return entries


def list_directory_contents(path: str) -> List[str]:
    """
    List the contents (files and directories) of a given folder (like 'ls').
    Accepts absolute or relative paths.
    """
    if not os.path.isabs(path):
        path = os.path.join(ALLOWED_DIRS[0], path)
    abs_path = os.path.abspath(path)

    if not is_allowed(abs_path):
        raise ValueError(f"Access denied: {abs_path} is outside the allowed directories.")
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"The directory {abs_path} does not exist.")
    if not os.path.isdir(abs_path):
        raise NotADirectoryError(f"{abs_path} is not a directory.")
    return os.listdir(abs_path)


def read_file(path: str) -> str:
    """Read and return the contents of a file (like 'cat')."""
    abs_path = os.path.abspath(path)
    if not is_allowed(abs_path):
        raise ValueError("Access denied: Path is outside allowed directories.")
    if not os.path.isfile(abs_path):
        raise FileNotFoundError(f"No such file: {abs_path}")
    with open(abs_path, 'r') as file:
        return file.read()


def create_file(path: str) -> str:
    """Create an empty file (like 'touch')."""
    # If path is relative, resolve it relative to the first allowed directory
    if not os.path.isabs(path):
        abs_path = os.path.join(ALLOWED_DIRS[0], path)
    else:
        abs_path = os.path.abspath(path)
    
    if not is_allowed(abs_path):
        raise ValueError("Access denied: Path is outside allowed directories.")
    if os.path.exists(abs_path):
        return f"File already exists: {abs_path}"
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    open(abs_path, 'a').close()
    return f"Created file: {abs_path}"


def make_directory(path: str) -> str:
    """Create a new directory (like 'mkdir')."""
    print(f"make_directory called with path: '{path}'")
    
    # If path is relative, resolve it relative to the first allowed directory
    if not os.path.isabs(path):
        abs_path = os.path.join(ALLOWED_DIRS[0], path)
    else:
        abs_path = os.path.abspath(path)
    
    print(f"Absolute path resolved to: '{abs_path}'")
    print(f"Allowed directories: {ALLOWED_DIRS}")
    
    if not is_allowed(abs_path):
        print(f"Access denied: {abs_path} is not in allowed directories")
        raise ValueError("Access denied: Path is outside allowed directories.")
    if os.path.exists(abs_path):
        return f"Directory already exists: {abs_path}"
    os.makedirs(abs_path)
    return f"Created directory: {abs_path}"


def remove_file_or_directory(path: str, recursive: Optional[bool] = False) -> str:
    """Delete a file or directory (like 'rm' or 'rm -r')."""
    abs_path = os.path.abspath(path)
    if not is_allowed(abs_path):
        raise ValueError("Access denied: Path is outside allowed directories.")
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"No such file or directory: {abs_path}")
    if os.path.isfile(abs_path):
        os.remove(abs_path)
        return f"Deleted file: {abs_path}"
    elif os.path.isdir(abs_path):
        if recursive:
            shutil.rmtree(abs_path)
            return f"Deleted directory and contents: {abs_path}"
        else:
            os.rmdir(abs_path)
            return f"Deleted empty directory: {abs_path}"
    else:
        raise ValueError(f"Unknown file type: {abs_path}")


def print_working_directory() -> str:
    """Return the current working directory (like 'pwd')."""
    cwd = os.getcwd()
    if is_allowed(cwd):
        return cwd
    return ALLOWED_DIRS[0]


def change_directory(path: str) -> str:
    """Change the current working directory (like 'cd')."""
    abs_path = os.path.abspath(path)
    if not is_allowed(abs_path):
        raise ValueError("Access denied: Path is outside allowed directories.")
    if not os.path.isdir(abs_path):
        raise NotADirectoryError(f"{abs_path} is not a directory.")
    os.chdir(abs_path)
    return f"Changed working directory to: {abs_path}"


def file_exists(path: str) -> bool:
    """Check if a file or directory exists (like 'test -e')."""
    abs_path = os.path.abspath(path)
    if not is_allowed(abs_path):
        raise ValueError("Access denied: Path is outside allowed directories.")
    return os.path.exists(abs_path)


def move_file_or_directory(source: str, destination: str) -> str:
    """Move or rename a file or directory (like 'mv')."""
    abs_source = os.path.abspath(source)
    abs_destination = os.path.abspath(destination)
    if not is_allowed(abs_source) or not is_allowed(abs_destination):
        raise ValueError("Access denied: Source or destination is outside allowed directories.")
    if not os.path.exists(abs_source):
        raise FileNotFoundError(f"No such file or directory: {abs_source}")
    os.makedirs(os.path.dirname(abs_destination), exist_ok=True)
    shutil.move(abs_source, abs_destination)
    return f"Moved {abs_source} to {abs_destination}"
