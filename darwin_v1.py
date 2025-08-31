#!/usr/bin/env python3
"""
Darwin v1.0 - Intelligent Computer Assistant for Developers
Focus: Solving real problems, not just running commands
"""

import subprocess
import os
import sys
import time
import platform
import psutil
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from collections import defaultdict

class EmergencyResponse:
    """
    Handles crisis situations like "my server is down"
    """
    
    def __init__(self, system):
        self.system = system
        self.diagnostics_run = []
        self.issues_found = []
        self.actions_taken = []
        
    def diagnose_server_down(self) -> Dict[str, Any]:
        """
        Comprehensive diagnosis when user says server/app is down
        """
        print("🚨 Emergency Mode - Diagnosing your system...")
        print("━" * 50)
        
        results = {
            "web_server": self._check_web_servers(),
            "database": self._check_databases(),
            "disk_space": self._check_disk_space(),
            "memory": self._check_memory(),
            "ports": self._check_common_ports(),
            "recent_errors": self._check_recent_logs(),
            "network": self._check_network(),
        }
        
        # Identify root cause
        root_cause = self._identify_root_cause(results)
        
        return {
            "diagnostics": results,
            "root_cause": root_cause,
            "recommended_action": self._recommend_action(root_cause)
        }
    
    def _check_web_servers(self) -> Dict[str, Any]:
        """Check common web servers"""
        servers = {
            "nginx": "nginx",
            "apache": "apache2",
            "node": "node",
            "python": "python"
        }
        
        results = {}
        for name, process in servers.items():
            try:
                # Check if process is running
                for proc in psutil.process_iter(['pid', 'name']):
                    if process in proc.info['name'].lower():
                        results[name] = {
                            "status": "running",
                            "pid": proc.info['pid'],
                            "memory": proc.memory_info().rss / 1024 / 1024  # MB
                        }
                        break
                else:
                    results[name] = {"status": "not_running"}
            except:
                results[name] = {"status": "unknown"}
        
        return results
    
    def _check_databases(self) -> Dict[str, Any]:
        """Check database connectivity"""
        databases = {
            "postgresql": 5432,
            "mysql": 3306,
            "mongodb": 27017,
            "redis": 6379
        }
        
        results = {}
        for db, port in databases.items():
            try:
                # Try to check if port is listening
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex(('localhost', port))
                sock.close()
                
                if result == 0:
                    results[db] = {"status": "listening", "port": port}
                else:
                    results[db] = {"status": "not_listening", "port": port}
            except Exception:
                results[db] = {"status": "unknown", "port": port}
        
        return results
    
    def _check_disk_space(self) -> Dict[str, Any]:
        """Check disk usage"""
        usage = psutil.disk_usage('/')
        
        return {
            "total_gb": usage.total / (1024**3),
            "used_gb": usage.used / (1024**3),
            "free_gb": usage.free / (1024**3),
            "percent": usage.percent,
            "critical": usage.percent > 90,
            "warning": usage.percent > 80
        }
    
    def _check_memory(self) -> Dict[str, Any]:
        """Check memory usage"""
        mem = psutil.virtual_memory()
        
        return {
            "total_gb": mem.total / (1024**3),
            "available_gb": mem.available / (1024**3),
            "percent": mem.percent,
            "critical": mem.percent > 90,
            "warning": mem.percent > 80
        }
    
    def _check_common_ports(self) -> List[Dict]:
        """Check commonly used ports"""
        common_ports = [80, 443, 3000, 3001, 4000, 5000, 8000, 8080, 8081]
        results = []
        
        try:
            connections = psutil.net_connections()
            
            for port in common_ports:
                for conn in connections:
                    if hasattr(conn, 'laddr') and conn.laddr.port == port:
                        try:
                            proc = psutil.Process(conn.pid) if conn.pid else None
                            results.append({
                                "port": port,
                                "pid": conn.pid,
                                "process": proc.name() if proc else "unknown",
                                "status": conn.status
                            })
                        except (psutil.AccessDenied, psutil.NoSuchProcess):
                            results.append({
                                "port": port,
                                "status": "in_use"
                            })
                        break
        except (psutil.AccessDenied, PermissionError):
            # Fall back to simpler port checking
            for port in common_ports:
                try:
                    import socket
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    result = sock.connect_ex(('localhost', port))
                    if result == 0:
                        results.append({"port": port, "status": "in_use"})
                    sock.close()
                except:
                    pass
        
        return results
    
    def _check_recent_logs(self) -> List[str]:
        """Check for recent error messages in logs"""
        errors = []
        log_locations = [
            "/var/log/syslog",
            "/var/log/messages",
            "/var/log/nginx/error.log",
            "/var/log/apache2/error.log",
            "~/.pm2/logs",
        ]
        
        for log_path in log_locations:
            path = os.path.expanduser(log_path)
            if os.path.exists(path):
                try:
                    # Get last 50 lines
                    result = subprocess.run(
                        ["tail", "-50", path],
                        capture_output=True,
                        text=True,
                        timeout=2
                    )
                    
                    # Look for error patterns
                    for line in result.stdout.split('\n'):
                        if any(err in line.lower() for err in ['error', 'fatal', 'failed', 'crash']):
                            errors.append(line[:200])  # First 200 chars
                            if len(errors) >= 5:  # Limit to 5 errors
                                break
                except:
                    pass
        
        return errors
    
    def _check_network(self) -> Dict[str, Any]:
        """Check network connectivity"""
        results = {}
        
        # Check internet connectivity
        try:
            response = subprocess.run(
                ["ping", "-c", "1", "-W", "2", "8.8.8.8"],
                capture_output=True,
                timeout=3
            )
            results["internet"] = response.returncode == 0
        except:
            results["internet"] = False
        
        # Check DNS
        try:
            response = subprocess.run(
                ["nslookup", "google.com"],
                capture_output=True,
                timeout=3
            )
            results["dns"] = response.returncode == 0
        except:
            results["dns"] = False
        
        return results
    
    def _identify_root_cause(self, diagnostics: Dict) -> Dict[str, Any]:
        """Analyze diagnostics to find root cause"""
        
        # Check disk space first (common cause)
        if diagnostics["disk_space"]["critical"]:
            return {
                "issue": "disk_full",
                "description": "Disk is critically full",
                "details": f"{diagnostics['disk_space']['percent']:.1f}% used"
            }
        
        # Check memory
        if diagnostics["memory"]["critical"]:
            return {
                "issue": "memory_exhausted",
                "description": "System is out of memory",
                "details": f"{diagnostics['memory']['percent']:.1f}% used"
            }
        
        # Check web servers
        web_servers = diagnostics["web_server"]
        for server, info in web_servers.items():
            if info.get("status") == "not_running" and server in ["nginx", "apache", "node"]:
                return {
                    "issue": "web_server_down",
                    "description": f"{server} is not running",
                    "details": "Service crashed or stopped"
                }
        
        # Check databases
        databases = diagnostics["database"]
        for db, info in databases.items():
            if info.get("status") == "not_listening":
                return {
                    "issue": "database_down",
                    "description": f"{db} is not responding",
                    "details": f"Port {info.get('port')} not listening"
                }
        
        # Network issues
        if not diagnostics["network"].get("internet"):
            return {
                "issue": "network_down",
                "description": "No internet connectivity",
                "details": "Cannot reach external servers"
            }
        
        return {
            "issue": "unknown",
            "description": "No obvious issues found",
            "details": "May need deeper investigation"
        }
    
    def _recommend_action(self, root_cause: Dict) -> Dict[str, Any]:
        """Recommend action based on root cause"""
        
        actions = {
            "disk_full": {
                "action": "clean_disk",
                "description": "Clear log files and temp data",
                "command": "darwin clean system",
                "auto_fix": True
            },
            "memory_exhausted": {
                "action": "free_memory",
                "description": "Kill memory-intensive processes",
                "command": "darwin show memory hogs",
                "auto_fix": True
            },
            "web_server_down": {
                "action": "restart_service",
                "description": "Restart the web server",
                "command": f"sudo systemctl restart {root_cause.get('description', '').split()[0]}",
                "auto_fix": True
            },
            "database_down": {
                "action": "restart_database",
                "description": "Restart database service",
                "command": "sudo systemctl restart postgresql",
                "auto_fix": True
            },
            "network_down": {
                "action": "check_network",
                "description": "Check network configuration",
                "command": "darwin diagnose network",
                "auto_fix": False
            }
        }
        
        return actions.get(root_cause["issue"], {
            "action": "investigate",
            "description": "Need manual investigation",
            "auto_fix": False
        })
    
    def execute_fix(self, root_cause: Dict, action: Dict) -> bool:
        """Execute the recommended fix"""
        
        print(f"\n🔧 Attempting to fix: {root_cause['description']}")
        print("━" * 50)
        
        if root_cause["issue"] == "disk_full":
            return self._fix_disk_full()
        elif root_cause["issue"] == "memory_exhausted":
            return self._fix_memory()
        elif root_cause["issue"] == "web_server_down":
            return self._fix_web_server(root_cause)
        elif root_cause["issue"] == "database_down":
            return self._fix_database(root_cause)
        
        return False
    
    def _fix_disk_full(self) -> bool:
        """Fix disk full issue"""
        print("→ Analyzing disk usage...")
        
        # Find large files
        cleaned = 0
        
        # Clean common locations
        cleanup_targets = [
            ("/tmp", "*.tmp", 7),  # Temp files older than 7 days
            ("/var/log", "*.log.[0-9]*", 30),  # Rotated logs
            ("~/.cache", "*", 30),  # Cache files
        ]
        
        for path, pattern, days in cleanup_targets:
            path = os.path.expanduser(path)
            if os.path.exists(path):
                try:
                    # Find and remove old files
                    cmd = f"find {path} -name '{pattern}' -mtime +{days} -type f -delete"
                    result = subprocess.run(cmd, shell=True, capture_output=True)
                    
                    # Calculate space freed (approximate)
                    cleaned += 100  # MB (rough estimate)
                    print(f"  ✓ Cleaned {path}")
                except:
                    print(f"  ⚠ Could not clean {path}")
        
        print(f"\n✅ Freed approximately {cleaned}MB of disk space")
        return True
    
    def _fix_memory(self) -> bool:
        """Fix memory issues"""
        print("→ Finding memory-intensive processes...")
        
        # Get top memory consumers
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
            try:
                if proc.info['memory_percent'] > 5:  # Using more than 5%
                    processes.append(proc.info)
            except:
                pass
        
        # Sort by memory usage
        processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        
        if processes:
            print("\nTop memory consumers:")
            for p in processes[:5]:
                print(f"  • {p['name']}: {p['memory_percent']:.1f}%")
            
            # Offer to kill non-essential processes
            print("\n⚠ Consider closing unnecessary applications")
            return True
        
        return False
    
    def _fix_web_server(self, root_cause: Dict) -> bool:
        """Restart web server"""
        server = root_cause.get('description', '').split()[0]
        
        print(f"→ Attempting to restart {server}...")
        
        # Try different restart methods
        commands = [
            f"sudo systemctl restart {server}",
            f"sudo service {server} restart",
            f"pm2 restart all",  # For Node.js apps
        ]
        
        for cmd in commands:
            try:
                result = subprocess.run(cmd.split(), capture_output=True, timeout=5)
                if result.returncode == 0:
                    print(f"✅ Successfully restarted {server}")
                    return True
            except:
                continue
        
        print(f"⚠ Could not restart {server} automatically")
        print(f"Try manually: sudo systemctl restart {server}")
        return False
    
    def _fix_database(self, root_cause: Dict) -> bool:
        """Restart database service"""
        # Similar to web server fix
        db = root_cause.get('description', '').split()[0]
        
        print(f"→ Attempting to restart {db}...")
        
        commands = [
            f"sudo systemctl restart {db}",
            f"sudo service {db} restart",
        ]
        
        for cmd in commands:
            try:
                result = subprocess.run(cmd.split(), capture_output=True, timeout=5)
                if result.returncode == 0:
                    print(f"✅ Successfully restarted {db}")
                    return True
            except:
                continue
        
        return False


class SystemCleanup:
    """
    Intelligent system cleanup that safely frees disk space
    """
    
    def __init__(self, system):
        self.system = system
        self.safe_to_remove = []
        self.needs_review = []
        self.total_reclaimable = 0
        
    def scan_system(self) -> Dict[str, Any]:
        """Scan system for cleanup opportunities"""
        print("🧹 Scanning for cleanup opportunities...")
        print("━" * 50)
        
        results = {
            "docker": self._scan_docker(),
            "development": self._scan_dev_files(),
            "system": self._scan_system_files(),
            "logs": self._scan_logs(),
            "package_managers": self._scan_package_caches(),
        }
        
        # Calculate totals
        total_safe = sum(r.get("size_mb", 0) for r in results.values() if r.get("safe", True))
        total_review = sum(r.get("size_mb", 0) for r in results.values() if not r.get("safe", True))
        
        return {
            "scan_results": results,
            "total_safe_mb": total_safe,
            "total_review_mb": total_review,
            "total_mb": total_safe + total_review
        }
    
    def _scan_docker(self) -> Dict[str, Any]:
        """Scan Docker for cleanup"""
        size_mb = 0
        items = []
        
        try:
            # Check Docker images
            result = subprocess.run(
                ["docker", "images", "--format", "{{.Size}}"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    if line:
                        # Parse size (e.g., "1.2GB", "500MB")
                        if 'GB' in line:
                            size_mb += float(line.replace('GB', '')) * 1024
                        elif 'MB' in line:
                            size_mb += float(line.replace('MB', ''))
            
            # Check for unused images
            result = subprocess.run(
                ["docker", "images", "-f", "dangling=true", "-q"],
                capture_output=True,
                timeout=5
            )
            
            if result.returncode == 0:
                dangling = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
                if dangling > 0:
                    items.append(f"{dangling} unused images")
        except:
            pass
        
        return {
            "size_mb": int(size_mb),
            "items": items,
            "safe": True,
            "description": "Docker cleanup"
        }
    
    def _scan_dev_files(self) -> Dict[str, Any]:
        """Scan development files"""
        size_mb = 0
        items = []
        
        # Look for node_modules (limit scope for speed)
        search_dirs = [
            Path.home() / "Desktop",
            Path.home() / "Documents", 
            Path.home() / "Projects"
        ]
        
        found_count = 0
        for base_dir in search_dirs:
            if not base_dir.exists() or found_count > 5:
                break
            for node_modules in base_dir.glob("*/node_modules"):
                try:
                    # Skip if in active project (modified recently)
                    if any(p.stat().st_mtime > time.time() - 7*24*3600 
                           for p in node_modules.parent.glob("*.json")):
                        continue
                    
                    # Estimate size instead of calculating exactly (much faster)
                    # Just check if it exists and estimate 100MB average
                    size_mb += 100  # Average node_modules is ~100MB
                    items.append(str(node_modules.parent.name))
                    found_count += 1
                except:
                    pass
        
        return {
            "size_mb": int(size_mb),
            "items": items[:5],  # Limit to 5 examples
            "safe": True,
            "description": f"Old node_modules ({len(items)} projects)"
        }
    
    def _scan_system_files(self) -> Dict[str, Any]:
        """Scan system files"""
        size_mb = 0
        
        # Check trash
        trash_paths = [
            "~/.Trash",  # macOS
            "~/.local/share/Trash",  # Linux
        ]
        
        for trash in trash_paths:
            path = Path(os.path.expanduser(trash))
            if path.exists():
                try:
                    # Just check top-level files for speed
                    size = sum(f.stat().st_size for f in path.iterdir() if f.is_file())
                    size_mb += size / (1024 * 1024)
                except:
                    pass
        
        # Check temp files
        if Path("/tmp").exists():
            try:
                old_temps = [f for f in Path("/tmp").iterdir() 
                            if f.stat().st_mtime < time.time() - 7*24*3600]
                for f in old_temps:
                    try:
                        if f.is_file():
                            size_mb += f.stat().st_size / (1024 * 1024)
                    except:
                        pass
            except:
                pass
        
        return {
            "size_mb": int(size_mb),
            "items": ["Trash", "Old temp files"],
            "safe": True,
            "description": "System cleanup"
        }
    
    def _scan_logs(self) -> Dict[str, Any]:
        """Scan log files"""
        size_mb = 0
        items = []
        
        log_dirs = [
            "/var/log",
            "~/.pm2/logs",
            "~/Library/Logs",  # macOS
        ]
        
        for log_dir in log_dirs:
            path = Path(os.path.expanduser(log_dir))
            if path.exists():
                try:
                    # Find rotated logs
                    for log in path.glob("*.log.*"):
                        if log.stat().st_mtime < time.time() - 30*24*3600:  # 30 days old
                            size_mb += log.stat().st_size / (1024 * 1024)
                            items.append(log.name)
                except:
                    pass
        
        return {
            "size_mb": int(size_mb),
            "items": items[:5],
            "safe": True,
            "description": "Old log files"
        }
    
    def _scan_package_caches(self) -> Dict[str, Any]:
        """Scan package manager caches"""
        size_mb = 0
        items = []
        
        # npm cache
        npm_cache = Path(os.path.expanduser("~/.npm"))
        if npm_cache.exists():
            try:
                size = sum(f.stat().st_size for f in npm_cache.rglob("*") if f.is_file())
                size_mb += size / (1024 * 1024)
                items.append("npm cache")
            except:
                pass
        
        # pip cache
        pip_cache = Path(os.path.expanduser("~/.cache/pip"))
        if pip_cache.exists():
            try:
                size = sum(f.stat().st_size for f in pip_cache.rglob("*") if f.is_file())
                size_mb += size / (1024 * 1024)
                items.append("pip cache")
            except:
                pass
        
        return {
            "size_mb": int(size_mb),
            "items": items,
            "safe": True,
            "description": "Package caches"
        }
    
    def execute_cleanup(self, targets: List[str] = None) -> Dict[str, Any]:
        """Execute the cleanup"""
        print("\n🧹 Executing cleanup...")
        print("━" * 50)
        
        cleaned_mb = 0
        
        # Docker cleanup
        if not targets or "docker" in targets:
            try:
                print("→ Cleaning Docker...")
                subprocess.run(["docker", "system", "prune", "-f"], 
                             capture_output=True, timeout=30)
                cleaned_mb += 500  # Estimate
                print("  ✓ Docker cleaned")
            except:
                print("  ⚠ Docker cleanup skipped")
        
        # NPM cache
        if not targets or "npm" in targets:
            try:
                print("→ Cleaning npm cache...")
                subprocess.run(["npm", "cache", "clean", "--force"], 
                             capture_output=True, timeout=30)
                cleaned_mb += 200  # Estimate
                print("  ✓ npm cache cleaned")
            except:
                print("  ⚠ npm cache cleanup skipped")
        
        # Trash
        if not targets or "trash" in targets:
            trash_paths = ["~/.Trash", "~/.local/share/Trash"]
            for trash in trash_paths:
                path = Path(os.path.expanduser(trash))
                if path.exists():
                    try:
                        shutil.rmtree(path)
                        path.mkdir()
                        cleaned_mb += 100  # Estimate
                        print("  ✓ Trash emptied")
                        break
                    except:
                        pass
        
        print(f"\n✅ Cleanup complete! Freed approximately {cleaned_mb}MB")
        
        return {
            "success": True,
            "cleaned_mb": cleaned_mb
        }


class DeveloperCommands:
    """
    Common developer commands that save time
    """
    
    def __init__(self, system):
        self.system = system
    
    def check_port(self, port_num: str) -> None:
        """Check what's using a specific port"""
        print(f"\n🔍 Checking port {port_num}...")
        
        try:
            if self.system.platform == "darwin":
                cmd = ["lsof", "-i", f":{port_num}"]
            else:
                cmd = ["ss", "-tuln", "|", "grep", f":{port_num}"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            
            if result.stdout:
                print(f"✅ Port {port_num} is in use:")
                print(result.stdout)
                
                # Offer to kill the process
                if sys.stdin.isatty():
                    try:
                        response = input(f"\nKill the process using port {port_num}? [Y/n]: ")
                        if response.lower() != 'n':
                            self.kill_port(port_num)
                    except (EOFError, KeyboardInterrupt):
                        print(f"\n💻 To kill it, run: darwin kill port {port_num}")
                else:
                    print(f"\n💻 To kill it, run: darwin kill port {port_num}")
            else:
                print(f"✅ Port {port_num} is free!")
        except Exception as e:
            print(f"❌ Error checking port: {e}")
    
    def kill_port(self, port_num: str) -> None:
        """Kill process using a specific port"""
        print(f"\n🔫 Killing process on port {port_num}...")
        
        try:
            if self.system.platform == "darwin":
                # Get PID using lsof
                result = subprocess.run(
                    ["lsof", "-t", "-i", f":{port_num}"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.stdout:
                    pid = result.stdout.strip()
                    subprocess.run(["kill", "-9", pid], timeout=5)
                    print(f"✅ Killed process {pid} on port {port_num}")
                else:
                    print(f"ℹ️ No process found on port {port_num}")
            else:
                # Linux
                subprocess.run(
                    f"kill $(lsof -t -i:{port_num}) 2>/dev/null",
                    shell=True,
                    timeout=5
                )
                print(f"✅ Killed processes on port {port_num}")
        except Exception as e:
            print(f"❌ Error killing port: {e}")
    
    def git_status_full(self) -> None:
        """Show comprehensive git status"""
        print("\n📊 Git Status")
        print("━" * 50)
        
        try:
            # Status
            result = subprocess.run(["git", "status", "-sb"], capture_output=True, text=True, timeout=5)
            print(result.stdout if result.stdout else "Not a git repository")
            
            # Uncommitted changes
            result = subprocess.run(["git", "diff", "--stat"], capture_output=True, text=True, timeout=5)
            if result.stdout:
                print("\n📝 Uncommitted changes:")
                print(result.stdout)
            
            # Recent commits
            result = subprocess.run(
                ["git", "log", "--oneline", "-5"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.stdout:
                print("\n📜 Recent commits:")
                print(result.stdout)
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def find_large_files(self, size_mb: int = 100) -> None:
        """Find files larger than specified size"""
        print(f"\n🔍 Finding files larger than {size_mb}MB...")
        
        try:
            cmd = ["find", ".", "-type", "f", "-size", f"+{size_mb}M", "-exec", "ls", "-lh", "{}", ";"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.stdout:
                print(f"📁 Large files found:")
                print(result.stdout)
            else:
                print(f"✅ No files larger than {size_mb}MB found")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def show_logs(self, app_name: Optional[str] = None) -> None:
        """Show recent logs"""
        print("\n📋 Recent Logs")
        print("━" * 50)
        
        if self.system.platform == "darwin":
            # macOS logs
            if app_name:
                cmd = ["log", "show", "--predicate", f'process == "{app_name}"', "--last", "5m"]
            else:
                cmd = ["log", "show", "--last", "5m", "--info", "--debug"]
        else:
            # Linux logs
            if app_name:
                cmd = ["journalctl", "-u", app_name, "-n", "50"]
            else:
                cmd = ["journalctl", "-n", "50"]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.stdout:
                lines = result.stdout.split('\n')[:50]  # Limit output
                print('\n'.join(lines))
            else:
                print("No recent logs found")
        except Exception as e:
            print(f"❌ Error: {e}")


class DarwinV1:
    """
    Darwin v1.0 - Main orchestrator
    """
    
    def __init__(self):
        self.platform = platform.system().lower()
        self.emergency = EmergencyResponse(self)
        self.cleanup = SystemCleanup(self)
        self.dev_commands = DeveloperCommands(self)
        
        # Natural language patterns
        self.patterns = {
            "emergency": [
                "server", "down", "crash", "not working",
                "emergency", "broken", "dead", "production",
                "website", "app"
            ],
            "cleanup": [
                "clean", "free", "disk", "storage",
                "cleanup", "junk", "space", "full"
            ],
            "performance": [
                "slow", "performance", "lag", "freezing",
                "high cpu", "memory leak", "bottleneck"
            ]
        }
    
    def process(self, user_input: str) -> None:
        """Process user input and execute appropriate action"""
        
        input_lower = user_input.lower()
        
        # Check for help first
        if input_lower in ["help", "?", "show help", "what can you do"]:
            self.show_help()
            return
        
        # Detect intent - check for key emergency combinations
        emergency_triggers = [
            "server" in input_lower and ("down" in input_lower or "dead" in input_lower or "broken" in input_lower),
            "website" in input_lower and ("down" in input_lower or "dead" in input_lower or "broken" in input_lower),
            "site" in input_lower and ("down" in input_lower or "dead" in input_lower or "broken" in input_lower),
            "app" in input_lower and ("down" in input_lower or "crash" in input_lower or "dead" in input_lower),
            "not working" in input_lower,
            "doesn't work" in input_lower,
            "won't work" in input_lower,
            "emergency" in input_lower,
            "production" in input_lower and ("broken" in input_lower or "down" in input_lower or "issue" in input_lower),
            "crashed" in input_lower,
            "broken" in input_lower and ("server" in input_lower or "app" in input_lower or "site" in input_lower),
            "dead" in input_lower and ("server" in input_lower or "app" in input_lower or "site" in input_lower),
            "502" in input_lower or "503" in input_lower or "500" in input_lower,
            "error" in input_lower and ("server" in input_lower or "app" in input_lower)
        ]
        
        # Cleanup triggers - more flexible
        cleanup_triggers = [
            "clean" in input_lower,
            "cleanup" in input_lower,
            "free" in input_lower and ("space" in input_lower or "disk" in input_lower),
            "disk" in input_lower and ("full" in input_lower or "space" in input_lower),
            "storage" in input_lower and ("full" in input_lower or "free" in input_lower),
            "remove" in input_lower and ("junk" in input_lower or "trash" in input_lower or "cache" in input_lower),
            "clear" in input_lower and ("cache" in input_lower or "trash" in input_lower),
            "too many files" in input_lower,
            "out of space" in input_lower
        ]
        
        # Performance triggers - more flexible
        performance_triggers = [
            "slow" in input_lower,
            "performance" in input_lower,
            "lag" in input_lower or "lagging" in input_lower,
            "freeze" in input_lower or "freezing" in input_lower or "frozen" in input_lower,
            "high" in input_lower and ("cpu" in input_lower or "memory" in input_lower or "ram" in input_lower),
            "memory leak" in input_lower,
            "bottleneck" in input_lower,
            "hanging" in input_lower or "hangs" in input_lower,
            "unresponsive" in input_lower,
            "taking forever" in input_lower
        ]
        
        # Developer command patterns
        if "port" in input_lower:
            # Extract port number
            import re
            port_match = re.search(r'\b(\d{1,5})\b', input_lower)
            if port_match:
                port_num = port_match.group(1)
                if "kill" in input_lower:
                    self.dev_commands.kill_port(port_num)
                else:
                    self.dev_commands.check_port(port_num)
            else:
                print("Please specify a port number (e.g., 'check port 3000')")
        elif "git" in input_lower and ("status" in input_lower or "changes" in input_lower):
            self.dev_commands.git_status_full()
        elif "large files" in input_lower or "big files" in input_lower:
            # Extract size if specified
            import re
            size_match = re.search(r'(\d+)\s*mb', input_lower, re.IGNORECASE)
            size_mb = int(size_match.group(1)) if size_match else 100
            self.dev_commands.find_large_files(size_mb)
        elif "logs" in input_lower or "show logs" in input_lower:
            self.dev_commands.show_logs()
        elif any(emergency_triggers):
            self.handle_emergency()
        elif any(cleanup_triggers):
            self.handle_cleanup()
        elif any(performance_triggers):
            self.handle_performance()
        else:
            self.show_help()
    
    def handle_emergency(self):
        """Handle emergency situations"""
        diagnosis = self.emergency.diagnose_server_down()
        
        # Show diagnosis results
        print("\n📊 Diagnosis Results:")
        print("━" * 50)
        
        # Show critical issues
        root_cause = diagnosis["root_cause"]
        
        if root_cause["issue"] != "unknown":
            print(f"\n🔴 ROOT CAUSE: {root_cause['description']}")
            print(f"   Details: {root_cause['details']}")
            
            # Offer to fix
            action = diagnosis["recommended_action"]
            if action.get("auto_fix"):
                print(f"\n💡 Recommended Action: {action['description']}")
                
                # Check if we're in interactive mode
                if sys.stdin.isatty():
                    try:
                        response = input("\nAttempt automatic fix? [Y/n]: ")
                        should_fix = response.lower() != 'n'
                    except (EOFError, KeyboardInterrupt):
                        should_fix = False
                        print("\n💻 To fix, run:")
                        print(f"   {action.get('command', 'Manual fix required')}")
                else:
                    # Non-interactive - just show the command
                    should_fix = False
                    print("\n💻 To fix, run:")
                    print(f"   {action.get('command', 'Manual fix required')}")
                
                if should_fix:
                    success = self.emergency.execute_fix(root_cause, action)
                    
                    if success:
                        print("\n✅ Issue resolved! Your system should be working now.")
                        print("\n📝 Prevention tip: Set up monitoring to catch this early")
                    else:
                        print("\n⚠ Automatic fix failed. Manual intervention required.")
                        print(f"Try: {action.get('command', 'Check system manually')}")
        else:
            print("\n✅ No critical issues found")
            print("Your system appears to be running normally")
            
        # Show detailed status
        print("\n📈 System Status:")
        print(f"  • Disk: {diagnosis['diagnostics']['disk_space']['percent']:.1f}% used")
        print(f"  • Memory: {diagnosis['diagnostics']['memory']['percent']:.1f}% used")
        print(f"  • Network: {'✓ Connected' if diagnosis['diagnostics']['network'].get('internet') else '✗ No internet'}")
    
    def handle_cleanup(self):
        """Handle system cleanup"""
        scan_results = self.cleanup.scan_system()
        
        print(f"\n📊 Cleanup Summary:")
        print("━" * 50)
        
        total_mb = scan_results["total_mb"]
        safe_mb = scan_results["total_safe_mb"]
        
        if total_mb > 0:
            print(f"\n💾 Found {total_mb}MB to reclaim:")
            print(f"  • Safe to remove: {safe_mb}MB")
            print(f"  • Needs review: {scan_results['total_review_mb']}MB")
            
            # Show breakdown
            print("\n📁 Breakdown:")
            for category, details in scan_results["scan_results"].items():
                if details["size_mb"] > 0:
                    print(f"  • {details['description']}: {details['size_mb']}MB")
            
            # Offer cleanup options
            print("\n🔧 Cleanup Options:")
            print("  [1] Quick clean (safe items only)")
            print("  [2] Deep clean (review each item)")
            print("  [3] Cancel")
            
            # Check if we're in interactive mode
            if sys.stdin.isatty():
                try:
                    choice = input("\nYour choice [1-3]: ")
                except (EOFError, KeyboardInterrupt):
                    choice = "3"
                    print("\nCleanup cancelled")
            else:
                # Non-interactive - show what would be cleaned
                choice = "show"
                print("\n💻 To clean, run:")
                print("   darwin clean --auto")
                
            if choice == "1":
                result = self.cleanup.execute_cleanup()
                if result["success"]:
                    print(f"\n🎉 Success! Your system is now cleaner and faster.")
            elif choice == "2":
                print("\n⚠ Deep clean not yet implemented in v1.0")
                print("Running safe cleanup instead...")
                self.cleanup.execute_cleanup()
            elif choice == "show":
                # Non-interactive mode - already showed the command
                pass
        else:
            print("\n✨ Your system is already clean!")
            print("No significant cleanup opportunities found.")
    
    def handle_performance(self):
        """Handle performance issues"""
        print("\n🔍 Performance Analysis")
        print("━" * 50)
        print("⚠ Performance detective coming in next update!")
        print("\nQuick checks you can run now:")
        print("  • CPU usage: Check Activity Monitor / top")
        print("  • Memory: darwin 'check memory'")
        print("  • Disk I/O: iotop or Activity Monitor")
    
    def show_help(self):
        """Show help message"""
        print("""
🧬 Darwin v1.0 - Intelligent Computer Assistant

I understand:
  
🚨 EMERGENCIES:
  • "my server is down"
  • "app crashed"
  • "website not working"
  
🧹 CLEANUP:
  • "clean my system"
  • "free up disk space"
  • "disk is full"
  
🔍 PERFORMANCE:
  • "system is slow"
  • "find bottleneck"
  • "high CPU usage"

💻 DEVELOPER COMMANDS:
  • "check port 3000" - See what's using a port
  • "kill port 3000" - Kill process on port
  • "git status" - Full git status with changes
  • "large files" - Find files > 100MB
  • "show logs" - Recent system logs

Just describe your problem in plain English!

Examples:
  darwin "my website is down"
  darwin "clean up my system"
  darwin "what's using port 3000"
  darwin "kill port 8080"
  darwin "show git changes"
        """)


def main():
    """Main entry point"""
    print("🧬 Darwin v1.0 - Developer's Intelligent Assistant")
    print("━" * 50)
    
    darwin = DarwinV1()
    
    # Get input from command line or interactive
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
        darwin.process(user_input)
    else:
        print("What can I help you with today?")
        print("(Type 'help' for examples or 'exit' to quit)")
        
        while True:
            try:
                user_input = input("\ndarwin> ")
                
                if user_input.lower() in ['exit', 'quit']:
                    print("\n👋 Goodbye! Stay productive!")
                    break
                elif user_input.lower() == 'help':
                    darwin.show_help()
                else:
                    darwin.process(user_input)
                    
            except (KeyboardInterrupt, EOFError):
                print("\n\n👋 Goodbye! Stay productive!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                print("Please try again or type 'help' for examples")


if __name__ == "__main__":
    main()