from .executor import TCLExecutor
from .project_ops import VivadoProjectOps


class BuildFlow:
    def __init__(self, executor: TCLExecutor, project_ops: VivadoProjectOps):
        self.executor = executor
        self.ops = project_ops

    def full_flow(self) -> bool:
        if not self.ops.exists():
            print("[!] Vivado project not found.")
            return False

        tcl = f"""
open_project {self.ops.project_file}

# Cari block design
set bd_files [get_files -of_objects [get_filesets sources_1] -filter "NAME=~*.bd"]
if {{$bd_files == ""}} {{
    puts "ERROR: No block design found."
    close_project
    exit 1
}}
open_bd_design [lindex $bd_files 0]

# Generate wrapper jika belum ada
set wrapper [get_files -of_objects [get_filesets sources_1] -filter "NAME=~*design_1_wrapper.v*"]
if {{$wrapper == ""}} {{
    make_wrapper -files [lindex $bd_files 0] -top -force
    set wrapper [get_files -of_objects [get_filesets sources_1] -filter "NAME=~*design_1_wrapper.v*"]
    if {{$wrapper == ""}} {{
        puts "ERROR: Cannot create wrapper"
        close_project
        exit 1
    }}
}}
set_property top design_1_wrapper [current_fileset]

# Add constraints
set constraints_file "{self.ops.project_path}/constraints.xdc"
if {{[file exists $constraints_file]}} {{
    set existing [get_files -of_objects [get_filesets constrs_1] -filter "NAME=~*constraints.xdc"]
    if {{$existing == ""}} {{
        add_files -fileset constrs_1 -norecurse $constraints_file
    }}
}}

update_compile_order -fileset sources_1

# Reset runs (abaikan error jika tidak ada)
catch {{reset_run synth_1}}
catch {{reset_run impl_1}}

# Synthesis
puts "Running synthesis..."
launch_runs synth_1 -jobs 8
wait_on_run synth_1
set synth_status [get_property STATUS [get_runs synth_1]]
puts "Synth status: $synth_status"
if {{![string match -nocase "*complete*" $synth_status]}} {{
    puts "ERROR: Synthesis failed (status=$synth_status)"
    close_project
    exit 1
}}

# Implementation + bitstream
puts "Running implementation and bitstream..."
launch_runs impl_1 -to_step write_bitstream -jobs 8
wait_on_run impl_1
set impl_status [get_property STATUS [get_runs impl_1]]
puts "Impl status: $impl_status"
if {{![string match -nocase "*complete*" $impl_status]}} {{
    puts "ERROR: Implementation failed (status=$impl_status)"
    close_project
    exit 1
}}

close_project
puts "BUILD SUCCESSFUL"
"""
        stdout, stderr = self.executor.run(tcl, timeout=3600, log_name="build")

        if stderr and "ERROR" in stderr:
            print(f"[!] Build error: {stderr}")
            return False

        # Verifikasi bitstream
        bitstream = (
            self.ops.project_path
            / "vivado_project"
            / f"{self.ops.project_path.name}.runs"
            / "impl_1"
            / "design_1_wrapper.bit"
        )

        if bitstream.exists():
            print("[+] Build completed and bitstream found.")
            return True
        else:
            print("[!] Build claimed success but bitstream not found.")
            return False
