"""
Vitis Builder - menggunakan Vitis Python API via `vitis -s` (Vitis 2025.2)
"""

import re
import shutil
import subprocess
import textwrap
from pathlib import Path
from typing import Optional

VITIS_BIN = "/opt/Xilinx/2025.2/Vitis/bin/vitis"  # Sesuaikan dengan path Anda


class VitisBuilder:
    def __init__(self, project_path: Path, env_file: Path):
        self.project_path = Path(project_path)
        self.env_file = Path(env_file)
        self.xsa_file = (
            self.project_path / "output" / "xsa" / f"{self.project_path.name}.xsa"
        )
        self.vitis_ws = self.project_path / "output" / "vitis_ws"
        self.platform_name = f"{self.project_path.name}_platform"
        self.app_name = f"{self.project_path.name}_app"
        self.domain_name = "standalone_microblaze_0"

    def _get_domain(self) -> str:
        platform_path = self.vitis_ws / self.platform_name
        if platform_path.exists():
            spr_file = platform_path / "platform.spr"
            if spr_file.exists():
                content = spr_file.read_text()
                match = re.search(r"standalone_microblaze_\d+", content)
                if match:
                    return match.group(0)
                match = re.search(r"standalone_\w+", content)
                if match:
                    return match.group(0)
        return "standalone_microblaze_0"

    def _run_vitis_python(self, script: str, log_name: str) -> bool:
        log_dir = self.project_path / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)

        script_file = log_dir / f"{log_name}.py"
        log_file = log_dir / f"{log_name}.log"
        script_file.write_text(textwrap.dedent(script))

        cmd = [VITIS_BIN, "-s", str(script_file)]

        try:
            with open(log_file, "w") as lf:
                result = subprocess.run(
                    cmd,
                    stdout=lf,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=600,
                )

            log_content = log_file.read_text()
            print(log_content)

            if result.returncode != 0:
                print(f"[!] {log_name} failed with code {result.returncode}")
                return False

            if "ERROR:" in log_content:
                return False

            return True

        except subprocess.TimeoutExpired:
            print(f"[!] {log_name} timed out")
            return False
        except Exception as e:
            print(f"[!] {log_name} error: {e}")
            return False

    def build_platform(self) -> bool:
        if not self.xsa_file.exists():
            print(f"[!] XSA file not found: {self.xsa_file}")
            print("    Please run 'export' first.")
            return False

        platform_dir = self.vitis_ws / self.platform_name
        if platform_dir.exists():
            shutil.rmtree(platform_dir)
        self.vitis_ws.mkdir(parents=True, exist_ok=True)

        script = f"""
import vitis
import sys

client = vitis.create_client()
client.set_workspace(path="{self.vitis_ws}")

try:
    platform = client.create_platform_component(
        name="{self.platform_name}",
        hw_design="{self.xsa_file}",
        os="standalone",
        cpu="microblaze_riscv_0",
    )
    platform.build()
    print("Platform build completed successfully.")
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
finally:
    vitis.dispose()
"""
        if not self._run_vitis_python(script, "build_platform"):
            return False

        self.domain_name = self._get_domain()
        print(f"[+] Platform built. Using domain: {self.domain_name}")
        return True

    def build_app(self, firmware_dir: str) -> bool:
        firmware_path = Path(firmware_dir).resolve()
        if not firmware_path.exists():
            print(f"[!] Firmware directory not found: {firmware_path}")
            return False

        platform_path = self.vitis_ws / self.platform_name
        if not platform_path.exists():
            print("[!] Platform not built. Running build_platform first...")
            if not self.build_platform():
                return False

        domain = self._get_domain()
        app_dir = self.vitis_ws / self.app_name
        if app_dir.exists():
            shutil.rmtree(app_dir)

        xpfm = (
            self.vitis_ws
            / self.platform_name
            / "export"
            / self.platform_name
            / f"{self.platform_name}.xpfm"
        )
        if not xpfm.exists():
            print(f"[!] XPFM not found at {xpfm}")
            return False

        script = f"""
import vitis
import sys
import os
from pathlib import Path

client = vitis.create_client()
client.set_workspace(path="{self.vitis_ws}")

try:
    app = client.create_app_component(
        name="{self.app_name}",
        platform="{xpfm}",
        domain="{domain}",
    )

    # Import source files
    firmware_path = "{firmware_path}"
    for root, dirs, files in os.walk(firmware_path):
        src_files = [f for f in files if f.endswith((".c", ".h", ".cpp", ".S", ".s"))]
        if src_files:
            app.import_files(
                from_loc=root,
                files=src_files,
                dest_dir_in_cmp="src",
            )

    # Build and check for ELF
    app.build()

    # Verify ELF was generated
    ws = Path(client.get_workspace())
    elf_candidates = [
        ws / "{self.app_name}" / "build" / "Debug" / "{self.app_name}.elf",
        ws / "{self.app_name}" / "Debug" / "{self.app_name}.elf",
        ws / "{self.app_name}" / "build" / "{self.app_name}.elf",
        ws / "{self.app_name}" / "{self.app_name}.elf",
    ]
    elf_found = False
    for cand in elf_candidates:
        if cand.exists():
            elf_found = True
            break
    if not elf_found:
        print("ERROR: Build failed - ELF file not generated")
        sys.exit(1)

    print("App build completed successfully.")
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
finally:
    vitis.dispose()
"""
        if not self._run_vitis_python(script, "build_app"):
            return False

        # Verify ELF exists again (double-check)
        elf = self._find_elf()
        if not elf:
            print("[!] ELF file not found after build")
            return False
        print(f"[+] Application built: {elf}")
        return True

    def run_app(self) -> bool:
        elf_file = self._find_elf()
        if not elf_file:
            print("[!] ELF file not found. Please run 'build-app' first.")
            return False

        bit_file = self._find_bitstream()
        xpfm = (
            self.vitis_ws
            / self.platform_name
            / "export"
            / self.platform_name
            / f"{self.platform_name}.xpfm"
        )
        if not xpfm.exists():
            print(f"[!] XPFM not found at {xpfm}")
            return False

        script = f"""
import vitis
import sys

client = vitis.create_client()

try:
    runner = client.create_runner(platform="{xpfm}")
    if "{bit_file}" and "{bit_file}" != "None":
        runner.program_device(bitstream="{bit_file}")
    runner.run(elf="{elf_file}", non_blocking=False)
    print("Application running successfully.")
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
finally:
    vitis.dispose()
"""
        return self._run_vitis_python(script, "run_app")

    def _find_elf(self) -> Optional[Path]:
        candidates = [
            self.vitis_ws / self.app_name / "build" / "Debug" / f"{self.app_name}.elf",
            self.vitis_ws / self.app_name / "Debug" / f"{self.app_name}.elf",
            self.vitis_ws / self.app_name / "Release" / f"{self.app_name}.elf",
            self.vitis_ws / self.app_name / f"{self.app_name}.elf",
        ]
        for cand in candidates:
            if cand.exists():
                return cand
        hits = list(self.vitis_ws.glob(f"**/{self.app_name}.elf"))
        return hits[0] if hits else None

    def _find_bitstream(self) -> Optional[Path]:
        hits = list(self.project_path.glob("vivado_project/*.runs/impl_1/*.bit"))
        if hits:
            return hits[0]
        hits = list((self.project_path / "output" / "bitstream").glob("*.bit"))
        return hits[0] if hits else None
