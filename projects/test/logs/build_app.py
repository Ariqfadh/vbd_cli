
import vitis
import sys
import os
from pathlib import Path

client = vitis.create_client()
client.set_workspace(path="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws")

try:
    app = client.create_app_component(
        name="test_app",
        platform="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/export/test_platform/test_platform.xpfm",
        domain="standalone_microblaze_0",
    )

    # Import source files
    firmware_path = "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/firmware"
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
        ws / "test_app" / "build" / "Debug" / "test_app.elf",
        ws / "test_app" / "Debug" / "test_app.elf",
        ws / "test_app" / "build" / "test_app.elf",
        ws / "test_app" / "test_app.elf",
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
    print(f"ERROR: {e}")
    sys.exit(1)
finally:
    vitis.dispose()
