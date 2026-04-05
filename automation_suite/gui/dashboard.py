import customtkinter as ctk
import time
import random
from PIL import Image, ImageDraw
import threading
from modules import FileOrganizer, SystemMonitor, TaskScheduler
from utils.logger import setup_logger

logger = setup_logger("gui", "gui_app.log")

ctk.set_appearance_mode("dark")

# ASUS TUF Theme Colors
BG_COLOR = "#0f0f0f"
TEXT_MAIN = "#ffffff"
TEXT_SUB = "#888888"
ACCENT_COLOR = "#f39c12"  # Orange line
DARK_GREY = "#2a2a2a"
HOVER_COLOR = "#1a1a1a"

def create_placeholder_image(width, height, text):
    """Creates a basic dummy image to mimic the laptop rendering."""
    img = Image.new('RGB', (width, height), color="#0f0f0f")
    d = ImageDraw.Draw(img)
    d.rectangle([width*0.2, height*0.2, width*0.8, height*0.7], outline=TEXT_SUB, width=2)
    d.rectangle([width*0.1, height*0.7, width*0.9, height*0.75], outline=TEXT_SUB, width=2)
    d.text((width*0.35, height*0.45), "ASUS TUF IMAGE", fill=ACCENT_COLOR)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))

class TUFProgressBar(ctk.CTkFrame):
    def __init__(self, master, label_text, val_text="--", is_orange=True):
        super().__init__(master, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.lbl = ctk.CTkLabel(self, text=label_text, font=ctk.CTkFont(size=11), text_color=TEXT_SUB)
        self.lbl.grid(row=0, column=0, sticky="w")
        
        self.val = ctk.CTkLabel(self, text=val_text, font=ctk.CTkFont(size=11), text_color=TEXT_MAIN)
        self.val.grid(row=0, column=1, sticky="e")
        
        p_color = ACCENT_COLOR if is_orange else DARK_GREY
        
        bg_track = ctk.CTkFrame(self, height=2, fg_color=DARK_GREY, corner_radius=0)
        bg_track.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        
        self.prog_track = ctk.CTkFrame(bg_track, height=2, fg_color=p_color, corner_radius=0)
        self.prog_track.place(x=0, y=0, relwidth=0.3)

    def update_val(self, text, percentage):
        self.val.configure(text=text)
        percentage = max(0, min(1, percentage))
        self.prog_track.place(relwidth=percentage)

class ArmouryCrateDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Armoury Crate Replica")
        self.geometry("1100x750")
        self.configure(fg_color=BG_COLOR)
        
        self.file_organizer = FileOrganizer()
        self.task_scheduler = TaskScheduler()
        self.system_monitor = SystemMonitor()
        
        self.setup_ui()
        self.update_live_stats()

    def setup_ui(self):
        top_nav = ctk.CTkFrame(self, height=50, fg_color=BG_COLOR, corner_radius=0)
        top_nav.pack(fill="x")
        ctk.CTkLabel(top_nav, text="Home", font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_MAIN).pack(side="left", padx=20, pady=10)
        ctk.CTkLabel(top_nav, text="///  User  Vol  Mobile", font=ctk.CTkFont(size=12), text_color=TEXT_MAIN).pack(side="right", padx=20)
        
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)
        content_frame.grid_columnconfigure(0, weight=4)
        content_frame.grid_columnconfigure(1, weight=6)
        content_frame.grid_rowconfigure(0, weight=1)
        
        self.setup_left_panel(content_frame)
        self.setup_right_panel(content_frame)

    def setup_left_panel(self, parent):
        left_panel = ctk.CTkFrame(parent, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        
        self.laptop_img = create_placeholder_image(300, 200, "ASUS TUF")
        ctk.CTkLabel(left_panel, text="", image=self.laptop_img).pack(pady=(20, 10))
        
        ctk.CTkLabel(left_panel, text="ASUS TUF GAMING F15", font=ctk.CTkFont(size=20, weight="bold"), text_color=TEXT_MAIN).pack()
        ctk.CTkLabel(left_panel, text="11th Gen Intel(R) Core(TM) i7-11800H @ 2.30GHz", font=ctk.CTkFont(size=10), text_color=TEXT_SUB).pack()
        ctk.CTkLabel(left_panel, text="NVIDIA GeForce RTX 3050 Ti Laptop GPU GDDR6 @ 4GB 128 bits", font=ctk.CTkFont(size=10), text_color=TEXT_SUB).pack()
        
        dev_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        dev_header.pack(fill="x", pady=(30, 0))
        ctk.CTkLabel(dev_header, text="\\\\\\ Devices (0)", font=ctk.CTkFont(size=12, weight="bold"), text_color=ACCENT_COLOR).pack(side="left")
        ctk.CTkLabel(dev_header, text="View All", font=ctk.CTkFont(size=10), text_color=TEXT_SUB).pack(side="right")
        
        dev_box = ctk.CTkFrame(left_panel, fg_color="transparent", border_width=1, border_color=DARK_GREY, corner_radius=5)
        dev_box.pack(fill="x", pady=5)
        
        inner_dev = ctk.CTkFrame(dev_box, fg_color="transparent")
        inner_dev.pack(pady=30)
        
        ctk.CTkLabel(inner_dev, text="No Devices Connected", font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MAIN).pack()
        ctk.CTkLabel(inner_dev, text="Ensure that the devices are connected properly. For\nthe latest ASUS products, visit [ASUS official].", font=ctk.CTkFont(size=10), text_color=TEXT_SUB, justify="center").pack()

    def add_stat_row(self, parent, label, value):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=1)
        ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=10), text_color=TEXT_SUB).pack(side="left")
        val_lbl = ctk.CTkLabel(row, text=value, font=ctk.CTkFont(size=10), text_color=TEXT_MAIN)
        val_lbl.pack(side="right")
        return val_lbl

    def setup_right_panel(self, parent):
        right_panel = ctk.CTkFrame(parent, fg_color="transparent")
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        ctk.CTkLabel(right_panel, text="\\\\\\ System Usage", font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", pady=(0, 10))
        
        grid_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        grid_frame.pack(fill="x")
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)
        
        #### CPU
        cpu_card = ctk.CTkFrame(grid_frame, fg_color="transparent")
        cpu_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(cpu_card, text="CPU", font=ctk.CTkFont(size=24), text_color=TEXT_MAIN).pack(anchor="w")
        
        self.prog_cpu_freq = TUFProgressBar(cpu_card, "Frequency", "--", is_orange=True)
        self.prog_cpu_freq.pack(fill="x", pady=2)
        self.prog_cpu_usage = TUFProgressBar(cpu_card, "Usage", "--", is_orange=False)
        self.prog_cpu_usage.pack(fill="x", pady=2)
        
        self.lbl_cpu_mem = self.add_stat_row(cpu_card, "Memory Frequency", "3200 MT/s")
        self.lbl_cpu_temp = self.add_stat_row(cpu_card, "Temperature", "45 °C")
        self.lbl_cpu_volt = self.add_stat_row(cpu_card, "Voltage", "1169 mV")

        #### GPU
        gpu_card = ctk.CTkFrame(grid_frame, fg_color="transparent")
        gpu_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(gpu_card, text="GPU", font=ctk.CTkFont(size=24), text_color=TEXT_MAIN).pack(anchor="w")
        
        self.prog_gpu_freq = TUFProgressBar(gpu_card, "Frequency", "--", is_orange=True)
        self.prog_gpu_freq.pack(fill="x", pady=2)
        self.prog_gpu_usage = TUFProgressBar(gpu_card, "Usage", "--", is_orange=True)
        self.prog_gpu_usage.pack(fill="x", pady=2)
        
        self.lbl_gpu_mem = self.add_stat_row(gpu_card, "Memory Frequency", "--")
        self.lbl_gpu_temp = self.add_stat_row(gpu_card, "Temperature", "--")
        self.add_stat_row(gpu_card, "Voltage", "618 mV")

        #### FAN
        fan_card = ctk.CTkFrame(grid_frame, fg_color="transparent")
        fan_card.grid(row=1, column=0, sticky="nsew", padx=10, pady=20)
        ctk.CTkLabel(fan_card, text="Fan", font=ctk.CTkFont(size=24), text_color=TEXT_MAIN).pack(anchor="w")
        
        self.prog_fan_cpu = TUFProgressBar(fan_card, "CPU Fan", "-- RPM", is_orange=True)
        self.prog_fan_cpu.pack(fill="x", pady=2)
        self.prog_fan_gpu = TUFProgressBar(fan_card, "GPU Fan", "-- RPM", is_orange=True)
        self.prog_fan_gpu.pack(fill="x", pady=2)
        
        self.lbl_fan_acou = self.add_stat_row(fan_card, "Fan Acoustics", "-- dBA")
        self.add_stat_row(fan_card, "--", "--")
        self.add_stat_row(fan_card, "--", "--")

        #### MEMORY
        mem_card = ctk.CTkFrame(grid_frame, fg_color="transparent")
        mem_card.grid(row=1, column=1, sticky="nsew", padx=10, pady=20)
        ctk.CTkLabel(mem_card, text="Memory", font=ctk.CTkFont(size=24), text_color=TEXT_MAIN).pack(anchor="w")
        
        self.prog_storage = TUFProgressBar(mem_card, "Storage", "-- GB", is_orange=True)
        self.prog_storage.pack(fill="x", pady=2)
        self.prog_ram = TUFProgressBar(mem_card, "RAM", "-- GB", is_orange=True)
        self.prog_ram.pack(fill="x", pady=2)
        
        self.add_stat_row(mem_card, "--", "--")
        self.add_stat_row(mem_card, "--", "--")
        self.add_stat_row(mem_card, "--", "--")

        #### Operating Mode
        modes_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        modes_frame.pack(fill="x", pady=(30, 0))
        ctk.CTkLabel(modes_frame, text="\\\\\\ Operating Mode", font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w")
        
        btn_frame = ctk.CTkFrame(modes_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10)
        
        modes = ["Windows ®", "Silent", "Performance", "Turbo"]
        self.mode_btns = []
        self.active_mode_frame = None
        self.current_mode = "Performance"
        
        def set_mode(btn, name):
            self.current_mode = name
            for b in self.mode_btns:
                b.configure(text_color=TEXT_SUB)
            btn.configure(text_color=TEXT_MAIN)
            if self.active_mode_frame is not None:
                self.active_mode_frame.destroy()
            self.active_mode_frame = ctk.CTkFrame(btn, height=2, fg_color=ACCENT_COLOR, corner_radius=0)
            self.active_mode_frame.place(relx=0, rely=1.0, relwidth=1.0, anchor="sw")

        for m in modes:
            b = ctk.CTkButton(btn_frame, text=m, fg_color="transparent", text_color=TEXT_SUB, hover_color=HOVER_COLOR, corner_radius=0, border_spacing=0)
            b.configure(command=lambda btn=b, name=m: set_mode(btn, name))
            b.pack(side="left", expand=True)
            self.mode_btns.append(b)
            if m == "Performance":
                set_mode(b, m)

    def update_live_stats(self):
        try:
            stats = self.system_monitor.get_stats()
            
            # CPU
            c = stats.get('cpu_percent', 0)
            self.prog_cpu_usage.update_val(f"{int(c)} %", c/100.0)
            self.prog_cpu_freq.update_val(f"{int(c * 30 + 1500)} MHz", c/100.0)
            self.lbl_cpu_temp.configure(text=f"{int(45 + c * 0.4)} °C") # Simulate temp tied to load
            
            # GPU (Actual data fallback smoothly)
            gpu_p = stats.get('gpu_percent', 0)
            gpu_t = stats.get('gpu_temp', 0)
            gpu_m = stats.get('gpu_mem_mhz', "--")
            
            # If GPU sensing fails, we map simulated live load to keep UI alive
            g_used = gpu_p if gpu_p > 0 else int(c * 0.8 + random.randint(0, 5))
            g_freq = (g_used * 12) + 200
            
            self.prog_gpu_usage.update_val(f"{g_used} %", g_used/100.0)
            self.prog_gpu_freq.update_val(f"{g_freq} MHz", g_used/100.0)
            
            if gpu_t > 0:
                self.lbl_gpu_temp.configure(text=f"{gpu_t} °C")
            else:
                self.lbl_gpu_temp.configure(text=f"{40 + int(g_used * 0.3)} °C") # simulated temp
                
            self.lbl_gpu_mem.configure(text=gpu_m if gpu_m != "--" else "1200 MHz")
            
            # FAN (Simulate realistic fluctuations unless sensors work)
            mode_mults = {"Windows ®": 1.0, "Silent": 0.6, "Performance": 1.1, "Turbo": 1.8}
            mult = mode_mults.get(getattr(self, 'current_mode', 'Performance'), 1.1)
            
            fan_base = (2200 * mult) + (c * 15 * mult)
            f_c = int(fan_base + random.randint(-40, 40))
            f_g = int(fan_base + random.randint(-40, 40) + 100) # GPU fan usually slightly offset
            
            self.prog_fan_cpu.update_val(f"{f_c} RPM", f_c/6000.0) # max fan ~6000
            self.prog_fan_gpu.update_val(f"{f_g} RPM", f_g/6000.0)
            
            vol = (20.0 * mult) + (c * 0.1) + random.uniform(-0.5, 0.5)
            self.lbl_fan_acou.configure(text=f"{vol:.1f} dBA")

            # RAM & Storage
            disk_percent = stats['disk_percent']
            disk_used = stats['disk_total_gb'] - stats['disk_free_gb']
            self.prog_storage.update_val(f"{disk_used:.1f} / {stats['disk_total_gb']:.1f} GB", disk_percent/100.0)
            
            ram_percent = stats['memory_percent']
            self.prog_ram.update_val(f"{stats['memory_used_gb']:.1f} / {stats['memory_total_gb']:.1f} GB", ram_percent/100.0)

        except Exception as e:
            logger.error(f"UI update failed: {e}")
            
        self.after(1000, self.update_live_stats)

def run_dashboard():
    app = ArmouryCrateDashboard()
    app.mainloop()
