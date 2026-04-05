import schedule
import time
import threading
from config import AppConfig
from utils.logger import setup_logger

logger = setup_logger("task_scheduler", "task_scheduler.log")

class TaskScheduler:
    def __init__(self):
        self.is_running = False
        self._thread = None

    def add_job_daily(self, time_str, job_func, *args, **kwargs):
        """Schedule a job daily at a specific time (HH:MM)."""
        schedule.every().day.at(time_str).do(job_func, *args, **kwargs)
        logger.info(f"Added daily job '{job_func.__name__}' at {time_str}")

    def add_job_interval(self, seconds, job_func, *args, **kwargs):
        """Schedule a job every X seconds."""
        schedule.every(seconds).seconds.do(job_func, *args, **kwargs)
        logger.info(f"Added interval job '{job_func.__name__}' every {seconds}s")

    def list_jobs(self):
        return schedule.get_jobs()

    def _run_loop(self):
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("Task Scheduler started in background.")

    def stop(self):
        self.is_running = False
        if self._thread:
            self._thread.join()
        schedule.clear()
        logger.info("Task Scheduler stopped and all jobs cleared.")
