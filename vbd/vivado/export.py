from .executor import TCLExecutor
from .project_ops import VivadoProjectOps


class XSAExporter:
    def __init__(self, executor: TCLExecutor, project_ops: VivadoProjectOps):
        self.executor = executor
        self.ops = project_ops

    def export(self) -> bool:
        if not self.ops.exists():
            print(
                "[!] Vivado project not found. Please run 'create_project.tcl' first."
            )
            return False

        if not self.ops.project_file or not self.ops.project_file.exists():
            print(f"[!] Project file not found: {self.ops.project_file}")
            print("    Please check your Vivado project directory.")
            return False

        xsa_dir = self.ops.project_path / "output" / "xsa"
        xsa_dir.mkdir(parents=True, exist_ok=True)
        xsa_file = xsa_dir / f"{self.ops.project_path.name}.xsa"

        tcl = f"""
open_project {self.ops.project_file}

set impl_run [get_runs impl_1 -quiet]
if {{$impl_run == ""}} {{
    puts "ERROR: No implementation run found. Please run 'build' first."
    close_project
    exit 1
}}

set impl_status [get_property STATUS $impl_run]
puts "Impl status: $impl_status"
if {{![string match -nocase "*complete*" $impl_status]}} {{
    puts "ERROR: Implementation not complete (status=$impl_status). Please run 'build' first."
    close_project
    exit 1
}}

write_hw_platform -fixed -force -file {xsa_file}

if {{[file exists {xsa_file}]}} {{
    puts "INFO: XSA successfully created: {xsa_file}"
    puts "INFO: File size: [file size {xsa_file}] bytes"
}} else {{
    puts "ERROR: XSA file was not created"
    close_project
    exit 1
}}

close_project
puts "Export completed successfully."
"""
        stdout, stderr = self.executor.run(tcl, timeout=600, log_name="export_xsa")
        print(stdout)

        if stderr and "ERROR" in stderr:
            print(f"[!] Export error: {stderr}")
            return False

        if xsa_file.exists():
            print(f"[+] XSA exported: {xsa_file}")
            return True
        else:
            print("[!] XSA file not generated after TCL execution.")
            return False
