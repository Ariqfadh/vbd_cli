#!/usr/bin/env python3
"""
Simplified CLI for VBD - only Vivado+Vitis flow
"""

import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

from .project_manager import ProjectManager
from .vitis_builder import VitisBuilder
from .vivado.build_flow import BuildFlow
from .vivado.executor import TCLExecutor
from .vivado.export import XSAExporter
from .vivado.project_ops import VivadoProjectOps

BANNER = r"""
  ██╗   ██╗██████╗ ██████╗
  ██║   ██║██╔══██╗██╔══██╗
  ██║   ██║██████╔╝██║  ██║
  ╚██╗ ██╔╝██╔══██╗██║  ██║
   ╚████╔╝ ██████╔╝██████╔╝
    ╚═══╝  ╚═════╝ ╚═════╝
  Vivado Block Designer  (simplified)
"""


class VBDCLI:
    def __init__(self):
        self.pm = ProjectManager()
        self.current_project: Optional[str] = None
        self.current_info: Optional[dict] = None
        self.executor: Optional[TCLExecutor] = None
        self.ops: Optional[VivadoProjectOps] = None
        self.build_flow: Optional[BuildFlow] = None
        self.exporter: Optional[XSAExporter] = None
        self.vitis: Optional[VitisBuilder] = None

    def _init_components(self):
        """Initialize Vivado and Vitis components for current project"""
        if not self.current_info:
            return False
        env_file = self.current_info.get("env_file")
        proj_path = Path(self.current_info["path"])
        if not env_file or not proj_path.exists():
            return False
        env_full = self.pm.root_dir / env_file
        self.executor = TCLExecutor(str(env_full), proj_path / "logs")
        self.ops = VivadoProjectOps(self.executor, proj_path)
        self.build_flow = BuildFlow(self.executor, self.ops)
        self.exporter = XSAExporter(self.executor, self.ops)
        self.vitis = VitisBuilder(proj_path, env_full)
        return True

    def _clear_screen(self):
        subprocess.run("clear" if sys.platform == "linux" else "cls", shell=True)

    def _show_banner(self):
        print(BANNER)
        print()

    def _show_help(self):
        print("\nAvailable commands:")
        print("=" * 40)
        print(
            "  run-all         - Run full flow (build → export → platform → app → run)"
        )
        print("  build           - Synthesis → Implementation → Bitstream")
        print("  export          - Export XSA for Vitis")
        print("  build-platform  - Build Vitis platform from XSA")
        print("  build-app       - Build application (firmware/)")
        print("  run-app         - Run application on target")
        print("  info            - Show project info")
        print("  back            - Return to main menu")
        print("  exit            - Quit")
        print()

    def _show_info(self):
        if not self.ops or not self.current_info:
            print("[!] No project open")
            return
        info = self.ops.get_info()
        print(f"\nProject: {self.current_project}")
        print(f"Path:    {self.current_info['path']}")
        print(f"Vivado project exists: {info['exists']}")
        if info["exists"]:
            print(f"Project file: {info['file']}")
        print()

    def _shell_cmd_run_all(self):
        """Run full flow: build -> export -> build-platform -> build-app -> run-app"""
        print("\n" + "=" * 60)
        print("STARTING FULL FLOW: build -> export -> platform -> app -> run")
        print("=" * 60 + "\n")

        # Step 1: build
        if not self.build_flow:
            print("[!] Build flow not initialized")
            return
        print("[1/5] Running Vivado build (synthesis → implementation → bitstream)...")
        if not self.build_flow.full_flow():
            print("[!] Build failed. Stopping full flow.")
            return
        print("[✓] Build completed.\n")

        # Step 2: export
        if not self.exporter:
            print("[!] Exporter not initialized")
            return
        print("[2/5] Exporting XSA...")
        if not self.exporter.export():
            print("[!] Export failed. Stopping full flow.")
            return
        print("[✓] XSA exported.\n")

        # Step 3: build-platform
        if not self.vitis:
            print("[!] Vitis builder not initialized")
            return
        print("[3/5] Building Vitis platform...")
        if not self.vitis.build_platform():
            print("[!] Platform build failed. Stopping full flow.")
            return
        print("[✓] Platform built.\n")

        # Step 4: build-app
        if not self.current_info:
            print("[!] No project info")
            return
        fw_dir = Path(self.current_info["path"]) / "firmware"
        if not fw_dir.exists():
            print(f"[!] Firmware directory not found: {fw_dir}")
            return
        print("[4/5] Building application...")
        if not self.vitis.build_app(str(fw_dir)):
            print("[!] App build failed. Stopping full flow.")
            return
        print("[✓] Application built.\n")

        # Step 5: run-app
        print("[5/5] Running application on target...")
        if not self.vitis.run_app():
            print("[!] Run failed.")
            return
        print("[✓] Application started.\n")

        print("=" * 60)
        print("FULL FLOW COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    def main_menu(self):
        while True:
            self._clear_screen()
            self._show_banner()
            print("=" * 50)
            print("  [1] Create new project (from template)")
            print("  [2] Open existing project")
            print("  [3] Delete project")
            print("  [4] Exit")
            print("=" * 50)
            choice = input("\n> ").strip()
            if choice == "1":
                self._create_from_template()
            elif choice == "2":
                self._open_project()
            elif choice == "3":
                self._delete_project()
            elif choice == "4":
                print("\n[!] Goodbye!")
                sys.exit(0)

    def _create_from_template(self):
        self._clear_screen()
        self._show_banner()
        print("=" * 50)
        print("CREATE PROJECT FROM TEMPLATE")
        print("=" * 50)

        templates_dir = Path(__file__).parent / "templates"
        if not templates_dir.exists():
            print("[!] No templates directory found!")
            input("\nPress Enter...")
            return

        templates = [t for t in templates_dir.iterdir() if t.is_dir()]
        if not templates:
            print("[!] No templates available!")
            input("\nPress Enter...")
            return

        print("\nAvailable templates:")
        template_list = []
        for i, t in enumerate(templates, 1):
            has_tcl = (t / "create_project.tcl").exists()
            if has_tcl:
                print(f"  [{i}] {t.name}")
                template_list.append(t)
            else:
                print(f"  [{i}] {t.name} [missing create_project.tcl]")
        print("  [0] Cancel")

        while True:
            choice = input("\nSelect template: ").strip()
            if choice == "0":
                return
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(template_list):
                    template_path = template_list[idx]
                    break
            print("[!] Invalid selection!")

        project_name = input("Project name: ").strip()
        if not project_name:
            print("[!] Name cannot be empty")
            input("Press Enter...")
            return
        if self.pm.project_exists(project_name):
            print(f"[!] Project '{project_name}' already exists")
            input("Press Enter...")
            return

        env_candidates = ["setenv.sh", "setenv.bat"]
        env_file = None
        for cand in env_candidates:
            if (self.pm.root_dir / cand).exists():
                env_file = cand
                break
        if not env_file:
            print("[!] No setenv.sh or setenv.bat found in VBD root")
            input("Press Enter...")
            return

        print(f"\n[+] Creating project '{project_name}'...")
        project_path = self.pm.projects_dir / project_name
        project_path.mkdir(parents=True, exist_ok=True)
        (project_path / "logs").mkdir(exist_ok=True)

        # Copy template contents
        for item in template_path.iterdir():
            if item.name == "firmware" and item.is_dir():
                shutil.copytree(item, project_path / "firmware")
                print("  ✓ Copied firmware/")
            elif item.is_file() and item.name in [
                "constraints.xdc",
                "create_project.tcl",
            ]:
                shutil.copy2(item, project_path / item.name)
                print(f"  ✓ Copied {item.name}")

        # Create output directories
        for d in ["output", "output/bitstream", "output/xsa", "output/vitis_ws"]:
            (project_path / d).mkdir(exist_ok=True)

        self.pm._save_project(project_name, env_file)

        # Run TCL script to create Vivado project
        wrapper_script = project_path / "run_vivado.sh"
        tcl_log = project_path / "logs/create_project.log"
        wrapper_content = f"""#!/bin/bash
source {self.pm.root_dir / env_file}
cd {project_path}
vivado -mode batch -source create_project.tcl -tclargs {project_name} ./vivado_project > {tcl_log} 2>&1
"""
        wrapper_script.write_text(wrapper_content)
        wrapper_script.chmod(0o755)

        print("\n[+] Running Vivado TCL script...")
        try:
            subprocess.run([str(wrapper_script)], timeout=600, check=True)
            print("[+] Vivado project created successfully!")
        except subprocess.CalledProcessError as e:
            print(f"[!] TCL script failed with code {e.returncode}")
            print(f"    Log: {tcl_log}")
        except subprocess.TimeoutExpired:
            print("[!] TCL script timed out")

        self.current_project = project_name
        self.current_info = self.pm.get_project(project_name)
        self._init_components()
        print(f"\n[+] Project '{project_name}' ready.")
        input("\nPress Enter to continue...")
        self._shell_mode()

    def _open_project(self):
        self._clear_screen()
        self._show_banner()
        print("=" * 50)
        print("OPEN EXISTING PROJECT")
        print("=" * 50)

        projects = self.pm.list_projects()
        if not projects:
            print("[!] No projects found!")
            input("\nPress Enter...")
            return

        print("\nAvailable projects:")
        for i, p in enumerate(projects, 1):
            print(f"  [{i}] {p}")
        print("  [0] Cancel")

        while True:
            choice = input("\nSelect project: ").strip()
            if choice == "0":
                return
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(projects):
                    self.current_project = projects[idx]
                    self.current_info = self.pm.get_project(projects[idx])
                    self._init_components()
                    print(f"\n[+] Opened project: {self.current_project}")
                    input("\nPress Enter to continue...")
                    self._shell_mode()
                    return
            print("[!] Invalid selection!")

    def _delete_project(self):
        self._clear_screen()
        self._show_banner()
        print("=" * 50)
        print("DELETE PROJECT")
        print("=" * 50)

        projects = self.pm.list_projects()
        if not projects:
            print("[!] No projects found!")
            input("\nPress Enter...")
            return

        print("\nAvailable projects:")
        for i, p in enumerate(projects, 1):
            print(f"  [{i}] {p}")
        print("  [0] Cancel")

        while True:
            choice = input("\nSelect project: ").strip()
            if choice == "0":
                return
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(projects):
                    if projects[idx] == self.current_project:
                        self.current_project = None
                        self.current_info = None
                        self.executor = self.ops = self.build_flow = self.exporter = (
                            self.vitis
                        ) = None
                    self.pm.delete_project(projects[idx])
                    print(f"[+] Deleted project: {projects[idx]}")
                    input("\nPress Enter to continue...")
                    return
            print("[!] Invalid selection!")

    def _shell_mode(self):
        while True:
            print()
            prompt = f"[{self.current_project}]> "
            try:
                cmd_line = input(prompt).strip()
            except EOFError:
                print()
                break
            if not cmd_line:
                continue
            try:
                parts = shlex.split(cmd_line)
            except ValueError as e:
                print(f"[!] Invalid command: {e}")
                continue
            cmd = parts[0].lower()

            if cmd == "back":
                break
            elif cmd == "exit":
                print("\n[!] Goodbye!")
                sys.exit(0)
            elif cmd == "help":
                self._show_help()
            elif cmd == "info":
                self._show_info()
            elif cmd == "run-all":
                self._shell_cmd_run_all()
            elif cmd == "build":
                if not self.build_flow:
                    print("[!] Build flow not initialized")
                else:
                    print("\n[+] Running Vivado build...")
                    if self.build_flow.full_flow():
                        print("[+] Build completed.")
                    else:
                        print("[!] Build failed")
            elif cmd == "export":
                if not self.exporter:
                    print("[!] Exporter not initialized")
                else:
                    print("\n[+] Exporting XSA...")
                    if self.exporter.export():
                        print("[+] XSA exported.")
                    else:
                        print("[!] Export failed")
            elif cmd == "build-platform":
                if not self.vitis:
                    print("[!] Vitis builder not initialized")
                else:
                    print("\n[+] Building Vitis platform...")
                    if self.vitis.build_platform():
                        print("[+] Platform built.")
                    else:
                        print("[!] Platform build failed")
            elif cmd == "build-app":
                if not self.vitis or not self.current_info:
                    print("[!] Vitis builder not initialized or no project info")
                else:
                    fw_dir = Path(self.current_info["path"]) / "firmware"
                    if not fw_dir.exists():
                        print(f"[!] Firmware directory not found: {fw_dir}")
                    else:
                        print("\n[+] Building application...")
                        if self.vitis.build_app(str(fw_dir)):
                            print("[+] Application built.")
                        else:
                            print("[!] App build failed")
            elif cmd == "run-app":
                if not self.vitis:
                    print("[!] Vitis builder not initialized")
                else:
                    print("\n[+] Running application on target...")
                    if self.vitis.run_app():
                        print("[+] Application started.")
                    else:
                        print("[!] Run failed")
            else:
                print(f"[!] Unknown command: {cmd}. Type 'help'.")


def main():
    cli = VBDCLI()
    cli.main_menu()


if __name__ == "__main__":
    main()
