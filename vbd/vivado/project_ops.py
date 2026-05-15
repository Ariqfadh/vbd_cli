from pathlib import Path

from .executor import TCLExecutor


class VivadoProjectOps:
    def __init__(self, executor: TCLExecutor, project_path: Path):
        self.executor = executor
        self.project_path = Path(project_path)
        self.vivado_dir = self.project_path / "vivado_project"
        self._update_project_file()

    def _update_project_file(self):
        # Cari semua file .xpr di vivado_dir (bisa langsung atau di subfolder)
        xpr_files = list(self.vivado_dir.glob("*.xpr"))
        if not xpr_files:
            # Coba cari di subfolder (misal project_1/project_1.xpr)
            xpr_files = list(self.vivado_dir.glob("*/*.xpr"))
        self.project_file = (
            xpr_files[0] if xpr_files else self.vivado_dir / "project_1.xpr"
        )

    def exists(self) -> bool:
        return self.vivado_dir.exists() and self.project_file.exists()

    def get_info(self) -> dict:
        return {
            "exists": self.exists(),
            "file": str(self.project_file) if self.project_file else None,
        }
