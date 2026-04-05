import psutil
from config import AppConfig
from utils.logger import setup_logger

logger = setup_logger("system_monitor", "system_monitor.log")

class SystemMonitor:
    def __init__(self):
        conf = AppConfig.get("system_monitor", {})
        self.cpu_threshold = conf.get("cpu_threshold_percent", 85)
        self.mem_threshold = conf.get("memory_threshold_percent", 85)
        self.disk_threshold = conf.get("disk_threshold_percent", 90)

    def get_stats(self):
        """Fetch current system statistics."""
        cpu = psutil.cpu_percent(interval=None) # Use None for instant non-blocking call in loops
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Try getting sensors available (often empty on Windows)
        temps = psutil.sensors_temperatures() if hasattr(psutil, "sensors_temperatures") else {}
        fans = psutil.sensors_fans() if hasattr(psutil, "sensors_fans") else {}
        
        gpu_stats = {"gpu_percent": 0, "gpu_temp": 0, "gpu_mem_mhz": "--"}
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            # Memory clock is roughly
            mem_clock = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_MEM)
            gpu_stats["gpu_percent"] = util.gpu
            gpu_stats["gpu_temp"] = temp
            gpu_stats["gpu_mem_mhz"] = f"{mem_clock} MHz"
        except Exception:
            pass # Fail silently if no NVIDIA GPU or pynvml error
            
        stats = {
            "cpu_percent": cpu,
            "memory_percent": mem.percent,
            "memory_used_gb": round(mem.used / (1024**3), 2),
            "memory_total_gb": round(mem.total / (1024**3), 2),
            "disk_percent": disk.percent,
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "disk_total_gb": round(disk.total / (1024**3), 2),
            **gpu_stats
        }
        return stats

    def check_thresholds(self, stats=None):
        """Check stats against thresholds and alert if exceeded."""
        if stats is None:
            stats = self.get_stats()
            
        alerts = []
        if stats["cpu_percent"] > self.cpu_threshold:
            alerts.append(f"High CPU usage: {stats['cpu_percent']}%")
        
        if stats["memory_percent"] > self.mem_threshold:
            alerts.append(f"High Memory usage: {stats['memory_percent']}%")
            
        if stats["disk_percent"] > self.disk_threshold:
            alerts.append(f"High Disk usage: {stats['disk_percent']}%")
            
        for alert in alerts:
            logger.warning(f"ALERT: {alert}")
            
        return alerts
        
    def log_current_status(self):
        stats = self.get_stats()
        logger.info(f"System Stats - CPU: {stats['cpu_percent']}%, RAM: {stats['memory_percent']}%, Disk: {stats['disk_percent']}%")
        self.check_thresholds(stats)
