import tkinter as tk
from tkinter import ttk, messagebox
import threading
from modules import FileOrganizer, SystemMonitor, TaskScheduler
from utils.logger import setup_logger

logger = setup_logger("gui", "gui_app.log")

class AutomationDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Comprehensive Automation Suite")
        self.geometry("800x600")
        
        # Core modules integration
        self.file_organizer = FileOrganizer()
        self.system_monitor = SystemMonitor()
        self.task_scheduler = TaskScheduler()
        
        self.create_widgets()
        
        # Start background monitor updater
        self.update_monitor()

    def create_widgets(self):
        # Create Notebook for Tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # --- File Organizer Tab ---
        self.tab_file_org = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_file_org, text="File Organizer")
        
        ttk.Label(self.tab_file_org, text="File Organizer (Watchdog)", font=('Helvetica', 14, 'bold')).pack(pady=20)
        self.lbl_org_status = ttk.Label(self.tab_file_org, text="Status: Stopped", foreground="red")
        self.lbl_org_status.pack(pady=10)
        
        self.btn_org_toggle = ttk.Button(self.tab_file_org, text="Start Organizer", command=self.toggle_organizer)
        self.btn_org_toggle.pack(pady=10)
        
        # --- System Monitor Tab ---
        self.tab_sys_mon = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_sys_mon, text="System Monitor")
        
        ttk.Label(self.tab_sys_mon, text="Real-time System Stats", font=('Helvetica', 14, 'bold')).pack(pady=20)
        
        self.lbl_cpu = ttk.Label(self.tab_sys_mon, text="CPU: -- %", font=('Helvetica', 12))
        self.lbl_cpu.pack(pady=5)
        self.lbl_ram = ttk.Label(self.tab_sys_mon, text="RAM: -- %", font=('Helvetica', 12))
        self.lbl_ram.pack(pady=5)
        self.lbl_disk = ttk.Label(self.tab_sys_mon, text="Disk: -- %", font=('Helvetica', 12))
        self.lbl_disk.pack(pady=5)
        
        # --- About Tab ---
        self.tab_about = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_about, text="About")
        ttk.Label(self.tab_about, text="Comprehensive Automation Suite\nVersion 1.0\nFully Modular Architecture", justify="center", font=('Helvetica', 12)).pack(pady=50)

    def toggle_organizer(self):
        if not self.file_organizer.is_running:
            self.file_organizer.start()
            self.lbl_org_status.config(text="Status: Running", foreground="green")
            self.btn_org_toggle.config(text="Stop Organizer")
        else:
            self.file_organizer.stop()
            self.lbl_org_status.config(text="Status: Stopped", foreground="red")
            self.btn_org_toggle.config(text="Start Organizer")

    def update_monitor(self):
        """Update system stats every second."""
        try:
            stats = self.system_monitor.get_stats()
            self.lbl_cpu.config(text=f"CPU: {stats['cpu_percent']} %")
            self.lbl_ram.config(text=f"RAM: {stats['memory_percent']} % ({stats['memory_used_gb']} GB / {stats['memory_total_gb']} GB)")
            self.lbl_disk.config(text=f"Disk: {stats['disk_percent']} % ({stats['disk_free_gb']} GB free)")
            
            # Simple UI alert if threshold exceeded
            alerts = self.system_monitor.check_thresholds(stats)
            if alerts:
                self.lbl_cpu.config(foreground="red")
            else:
                self.lbl_cpu.config(foreground="black")
                
        except Exception as e:
            logger.error(f"Error updating monitor UI: {e}")
            
        self.after(1000, self.update_monitor)

    def on_closing(self):
        """Cleanly shutdown threads gracefully."""
        if self.file_organizer.is_running:
            self.file_organizer.stop()
        if self.task_scheduler.is_running:
            self.task_scheduler.stop()
        self.destroy()

def run_app():
    app = AutomationDashboard()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
