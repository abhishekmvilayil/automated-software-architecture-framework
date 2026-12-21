from __future__ import annotations

import os
import shutil
import stat
from urllib.parse import urlparse

from git import Repo


def _remove_readonly(func, path, exc_info):
    """Error handler for shutil.rmtree to remove read-only files on Windows."""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def _derive_repo_folder_name(repo_url: str) -> str:
    cleaned = repo_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    path = parsed.path if parsed.path else cleaned
    repo_name = os.path.basename(path.rstrip("/"))
    if repo_name.endswith(".git"):
        repo_name = repo_name[:-4]
    return repo_name or "repo"


def clone_repo(repo_url: str, workspace_dir: str = "repo") -> str:
    """
    Clone a repository URL into `workspace_dir/<repo_name>`, or reuse local path if provided.
    """
    if not repo_url or not repo_url.strip():
        raise ValueError("Repository URL or directory path cannot be empty.")

    target = repo_url.strip()

    # Support local directory path analysis
    if os.path.isdir(target):
        return os.path.abspath(target)

    os.makedirs(workspace_dir, exist_ok=True)
    folder_name = _derive_repo_folder_name(target)
    local_repo_dir = os.path.join(workspace_dir, folder_name)

    if os.path.exists(local_repo_dir):
        if os.path.isdir(local_repo_dir) and os.listdir(local_repo_dir):
            return local_repo_dir
        shutil.rmtree(local_repo_dir, onerror=_remove_readonly)

    Repo.clone_from(target, local_repo_dir)
    return local_repo_dir


def clean_repo_workspace(workspace_dir: str = "repo") -> None:
    """Optional helper: remove downloaded repositories safely on Windows."""
    if os.path.isdir(workspace_dir):
        shutil.rmtree(workspace_dir, onerror=_remove_readonly)

