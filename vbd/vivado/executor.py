"""
TCL Executor - Low level Vivado TCL execution via subprocess
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Tuple


class TCLExecutor:
    """Execute TCL scripts in Vivado batch mode"""

    def __init__(self, env_file: str, log_dir: Path):
        self.env_file = Path(env_file)
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def run(
        self, tcl_content: str, timeout: int = 600, log_name: str = "vivado"
    ) -> Tuple[str, str]:
        """
        Execute TCL content in Vivado batch mode

        Returns:
            Tuple[str, str]: (stdout, stderr)
        """
        tcl_file = None
        wrapper_file = None
        log_file = self.log_dir / f"{log_name}.log"
        jou_file = self.log_dir / f"{log_name}.jou"

        try:
            # Write TCL to temp file
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".tcl", delete=False
            ) as f:
                f.write(tcl_content)
                tcl_file = f.name

            # Create wrapper script that sources environment
            wrapper_content = f"""#!/bin/bash
source {self.env_file}
vivado -mode batch -source {tcl_file} -log {log_file} -journal {jou_file}
"""
            wrapper_file = tcl_file + ".sh"
            with open(wrapper_file, "w") as f:
                f.write(wrapper_content)

            os.chmod(wrapper_file, 0o755)

            # Execute
            result = subprocess.run(
                [wrapper_file],
                capture_output=True,
                text=True,
                timeout=timeout,
                env=os.environ.copy(),
            )
            return result.stdout, result.stderr

        except subprocess.TimeoutExpired:
            return "", "ERROR: Vivado command timed out"
        except Exception as e:
            return "", f"ERROR: {str(e)}"
        finally:
            # Cleanup temp files
            for f in [tcl_file, wrapper_file]:
                if f and Path(f).exists():
                    try:
                        Path(f).unlink()
                    except:
                        pass
