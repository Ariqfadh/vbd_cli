# vbd/project_manager.py
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional


class ProjectManager:
    """Manage VBD projects: list, create, open, delete."""

    def __init__(self):
        self.root_dir = Path(__file__).parent.parent
        self.projects_dir = self.root_dir / "projects"
        self.index_file = self.projects_dir / "projects_index.json"
        self.projects_dir.mkdir(exist_ok=True)
        self._projects: Dict[str, dict] = {}
        self._load_index()

    def _load_index(self) -> None:
        if self.index_file.exists():
            try:
                with open(self.index_file, "r") as f:
                    data = json.load(f)
                    self._projects = data.get("projects", {})
            except (json.JSONDecodeError, IOError):
                self._projects = {}
        else:
            self._projects = {}

    def _save_index(self) -> None:
        data = {"projects": self._projects}
        with open(self.index_file, "w") as f:
            json.dump(data, f, indent=2)

    def _save_project(self, name: str, env_file: str) -> None:
        project_path = self.projects_dir / name
        constraints_file = project_path / "constraints.xdc"
        self._projects[name] = {
            "name": name,
            "path": str(project_path),
            "env_file": env_file,
            "env_file_relative": env_file,
            "constraints": str(constraints_file) if constraints_file.exists() else None,
        }
        self._save_index()

    def create_project(self, name: str, env_file: str) -> bool:
        if self.project_exists(name):
            return False
        project_path = self.projects_dir / name
        project_path.mkdir(parents=True, exist_ok=True)
        (project_path / "logs").mkdir(exist_ok=True)
        for sub in ["output", "output/bitstream", "output/xsa", "output/vitis_ws"]:
            (project_path / sub).mkdir(exist_ok=True)
        self._save_project(name, env_file)
        return True

    def list_projects(self) -> List[str]:
        return list(self._projects.keys())

    def project_exists(self, name: str) -> bool:
        return name in self._projects

    def get_project(self, name: str) -> Optional[dict]:
        return self._projects.get(name)

    def delete_project(self, name: str) -> bool:
        if name not in self._projects:
            return False
        project_path = Path(self._projects[name]["path"])
        if project_path.exists():
            shutil.rmtree(project_path)
        del self._projects[name]
        self._save_index()
        return True
