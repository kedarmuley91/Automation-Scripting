import argparse
import sys
# Removed tkinter import
from modules.workflow import WorkflowAutomation
from modules.system_monitor.monitor import SystemMonitor
from utils.logger import setup_logger

logger = setup_logger("main", "main.log")

def run_cli():
    parser = argparse.ArgumentParser(description="Comprehensive Automation Suite CLI")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # GUI Command
    subparsers.add_parser("gui", help="Launch the GUI Dashboard")
    
    # Workflow Command
    workflow_parser = subparsers.add_parser("workflow", help="Run an automated workflow")
    workflow_parser.add_argument("--url", required=True, help="URL to scrape")
    workflow_parser.add_argument("--email", required=True, help="Email to send report to")
    
    # Monitor command
    subparsers.add_parser("monitor", help="Print current system stats")

    args = parser.parse_args()

    if args.command == "gui":
        import os
        logger.info("Starting Streamlit Web Application...")
        os.system("streamlit run gui/streamlit_app.py")
    elif args.command == "workflow":
        logger.info("Starting CLI Workflow Mode...")
        workflow = WorkflowAutomation()
        workflow.daily_report_workflow(args.url, args.email)
    elif args.command == "monitor":
        monitor = SystemMonitor()
        stats = monitor.get_stats()
        print(f"CPU: {stats['cpu_percent']}%\nRAM: {stats['memory_percent']}%\nDisk: {stats['disk_percent']}%")
    else:
        parser.print_help()

if __name__ == "__main__":
    run_cli()
