import streamlit as st
import time
import random
import os
import sys

# Ensure modules can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules import SystemMonitor

st.set_page_config(page_title="Automation Suite Dashboard", layout="wide", page_icon="⚙️")

# Initialize monitor purely in session state to hold persistence
if 'monitor' not in st.session_state:
    st.session_state.monitor = SystemMonitor()

if 'run_loop' not in st.session_state:
    st.session_state.run_loop = True

if 'organizer' not in st.session_state:
    from modules import FileOrganizer, TaskScheduler
    st.session_state.organizer = FileOrganizer()
    st.session_state.scheduler = TaskScheduler()

def get_live_metrics():
    stats = st.session_state.monitor.get_stats()
    c = stats.get('cpu_percent', 0)
    
    # GPU Simulate/fallback
    gpu_p = stats.get('gpu_percent', 0)
    gpu_t = stats.get('gpu_temp', 0)
    gpu_m = stats.get('gpu_mem_mhz', "--")
    g_used = gpu_p if gpu_p > 0 else int(c * 0.8 + random.randint(0, 5))
    g_freq = (g_used * 12) + 200
    
    # FAN Simulate
    mult = 1.1 # Default performance Mode
    fan_base = (2200 * mult) + (c * 15 * mult)
    f_c = int(fan_base + random.randint(-40, 40))
    f_g = int(fan_base + random.randint(-40, 40) + 100)
    vol = (20.0 * mult) + (c * 0.1) + random.uniform(-0.5, 0.5)

    disk_used = stats['disk_total_gb'] - stats['disk_free_gb']
    
    return {
        "cpu_usage": c,
        "cpu_freq": int(c * 30 + 1500),
        "cpu_temp": int(45 + c * 0.4),
        "gpu_usage": g_used,
        "gpu_freq": g_freq,
        "gpu_temp": gpu_t if gpu_t > 0 else int(40 + g_used * 0.3),
        "fan_cpu": f_c,
        "fan_gpu": f_g,
        "fan_acou": vol,
        "disk_used": disk_used,
        "disk_total": stats['disk_total_gb'],
        "disk_percent": stats['disk_percent'],
        "ram_used": stats['memory_used_gb'],
        "ram_total": stats['memory_total_gb'],
        "ram_percent": stats['memory_percent']
    }

metrics = get_live_metrics()

# --- CSS to remove card padding and simulate perfectly flat Armoury Crate layout ---
st.markdown("""
<style>
    [data-testid="block-container"] {
        padding: 2rem 5rem;
    }
    .metric-value { font-size: 24px; font-weight: bold; color: #ffffff; }
    .metric-label { font-size: 12px; color: #888888; }
    .row-item { display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 2px; }
    .val { color: #ffffff; }
    .lbl { color: #888888; }
    .tuf-title { font-size: 24px; color: #ffffff; margin-bottom: 5px; }
    hr { margin: 5px 0px 10px 0px; border-color: #333333; }
</style>
""", unsafe_allow_html=True)


col_left, col_right = st.columns([1, 2])

with col_left:
    st.markdown("<br><p style='color:#f39c12; font-weight:bold; font-size:12px;'>\\\\\\ Connected Modules</p>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("<div style='padding: 10px;'>", unsafe_allow_html=True)
        # Using Streamlit Toggle widgets mapping to backend logic
        org_on = st.toggle("File Organizer", value=st.session_state.organizer.is_running)
        if org_on and not st.session_state.organizer.is_running:
            st.session_state.organizer.start()
        elif not org_on and st.session_state.organizer.is_running:
            st.session_state.organizer.stop()
            
        sch_on = st.toggle("Task Scheduler", value=st.session_state.scheduler.is_running)
        if sch_on and not st.session_state.scheduler.is_running:
            st.session_state.scheduler.start()
        elif not sch_on and st.session_state.scheduler.is_running:
            st.session_state.scheduler.stop()
        st.markdown("</div>", unsafe_allow_html=True)
    



with col_right:
    st.markdown("<p style='font-weight:bold; font-size:12px;'>\\\\\\ System Usage</p>", unsafe_allow_html=True)
    
    col_rt1, col_rt2 = st.columns(2)
    
    with col_rt1:
        st.markdown("<div class='tuf-title'>CPU</div><hr>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Frequency</span><span class='val'>{metrics['cpu_freq']} MHz</span></div>", unsafe_allow_html=True)
        st.progress(metrics['cpu_freq'] / 5000.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>Usage</span><span class='val'>{int(metrics['cpu_usage'])} %</span></div>", unsafe_allow_html=True)
        st.progress(metrics['cpu_usage'] / 100.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>Memory Frequency</span><span class='val'>3200 MT/s</span></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Temperature</span><span class='val'>{metrics['cpu_temp']} °C</span></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Voltage</span><span class='val'>1169 mV</span></div><br>", unsafe_allow_html=True)
        
        st.markdown("<div class='tuf-title'>Fan</div><hr>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>CPU Fan</span><span class='val'>{metrics['fan_cpu']} RPM</span></div>", unsafe_allow_html=True)
        st.progress(metrics['fan_cpu'] / 6000.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>GPU Fan</span><span class='val'>{metrics['fan_gpu']} RPM</span></div>", unsafe_allow_html=True)
        st.progress(metrics['fan_gpu'] / 6000.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>Fan Acoustics</span><span class='val'>{metrics['fan_acou']:.1f} dBA</span></div>", unsafe_allow_html=True)

    with col_rt2:
        st.markdown("<div class='tuf-title'>GPU</div><hr>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Frequency</span><span class='val'>{metrics['gpu_freq']} MHz</span></div>", unsafe_allow_html=True)
        st.progress(metrics['gpu_freq'] / 2000.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>Usage</span><span class='val'>{int(metrics['gpu_usage'])} %</span></div>", unsafe_allow_html=True)
        st.progress(metrics['gpu_usage'] / 100.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>Memory Frequency</span><span class='val'>1200 MHz</span></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Temperature</span><span class='val'>{metrics['gpu_temp']} °C</span></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Voltage</span><span class='val'>618 mV</span></div><br>", unsafe_allow_html=True)

        st.markdown("<div class='tuf-title'>Memory</div><hr>", unsafe_allow_html=True)
        st.markdown(f"<div class='row-item'><span class='lbl'>Storage</span><span class='val'>{metrics['disk_used']:.1f} / {metrics['disk_total']:.1f} GB</span></div>", unsafe_allow_html=True)
        st.progress(metrics['disk_percent'] / 100.0)
        st.markdown(f"<div class='row-item'><span class='lbl'>RAM</span><span class='val'>{metrics['ram_used']:.1f} / {metrics['ram_total']:.1f} GB</span></div>", unsafe_allow_html=True)
        st.progress(metrics['ram_percent'] / 100.0)


# Streamlit loop refresh
if st.session_state.run_loop:
    time.sleep(1)
    st.rerun()
