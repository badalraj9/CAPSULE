import sys
import psutil
import platform
import os
from typing import Dict, List, Any
from core.error_handler import get_logger

logger = get_logger("capability_checker")

class CapabilityChecker:
    def check(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if the system meets the given requirements.
        Returns a detailed report.
        """
        results = {
            "can_load": True,
            "checks": {},
            "warnings": [],
            "errors": []
        }

        # 1. System Requirements (RAM, Disk, OS)
        if "system" in requirements:
            self._check_system(requirements["system"], results)

        # 2. Permissions (Simulated for Phase 1)
        if "permissions" in requirements:
            self._check_permissions(requirements["permissions"], results)

        # 3. Python Environment
        self._check_python(results)

        # 4. Internet Connectivity (Optional check)
        # self._check_internet(results)

        if results["errors"]:
            results["can_load"] = False

        return results

    def _check_system(self, sys_reqs: Dict[str, Any], results: Dict[str, Any]):
        # RAM Check
        if "min_ram_mb" in sys_reqs:
            min_ram = sys_reqs["min_ram_mb"]
            available_ram = psutil.virtual_memory().available / (1024 * 1024)
            pass_check = available_ram >= min_ram
            results["checks"]["ram"] = {
                "required": min_ram,
                "available": int(available_ram),
                "pass": pass_check
            }
            if not pass_check:
                results["errors"].append(f"Insufficient RAM: Required {min_ram}MB, Available {int(available_ram)}MB")

        # Disk Check
        if "min_storage_mb" in sys_reqs:
            min_disk = sys_reqs["min_storage_mb"]
            usage = psutil.disk_usage(os.getcwd())
            available_disk = usage.free / (1024 * 1024)
            pass_check = available_disk >= min_disk
            results["checks"]["disk"] = {
                "required": min_disk,
                "available": int(available_disk),
                "pass": pass_check
            }
            if not pass_check:
                results["errors"].append(f"Insufficient Disk Space: Required {min_disk}MB, Available {int(available_disk)}MB")

        # Platform Check
        if "platforms" in sys_reqs:
            required_platforms = sys_reqs["platforms"]
            current_os = platform.system().lower()
            # map 'darwin' to 'macos'
            if current_os == 'darwin':
                current_os = 'macos'

            pass_check = current_os in required_platforms
            results["checks"]["platform"] = {
                "required": required_platforms,
                "current": current_os,
                "pass": pass_check
            }
            if not pass_check:
                results["errors"].append(f"OS mismatch: Required {required_platforms}, Current {current_os}")

    def _check_permissions(self, permissions: List[str], results: Dict[str, Any]):
        # Phase 1: We assume all requested permissions are granted but log them.
        # Real implementation would verify user consent or ACLs.
        results["checks"]["permissions"] = {
            "requested": permissions,
            "granted": True, # For now
            "pass": True
        }
        # Example check: Write access
        if "file_system_write" in permissions:
             if not os.access(os.getcwd(), os.W_OK):
                 results["checks"]["permissions"]["pass"] = False
                 results["errors"].append("Write permission denied in current directory")

    def _check_python(self, results: Dict[str, Any]):
        # Check python version (Require 3.10+)
        v = sys.version_info
        pass_check = v.major == 3 and v.minor >= 10
        results["checks"]["python"] = {
            "required": "3.10+",
            "current": f"{v.major}.{v.minor}.{v.micro}",
            "pass": pass_check
        }
        if not pass_check:
            results["errors"].append(f"Python version incompatible: {v.major}.{v.minor}")

capability_checker = CapabilityChecker()
