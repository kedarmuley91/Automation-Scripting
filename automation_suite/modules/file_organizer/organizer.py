import os
import shutil
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from config import AppConfig
from utils.logger import setup_logger

logger = setup_logger("file_organizer", "file_organizer.log")

class FileMoveHandler(FileSystemEventHandler):
    def __init__(self, source_dir, categories):
        self.source_dir = Path(source_dir)
        self.categories = categories
        # Build a flat extension to category map
        self.ext_to_category = {}
        for category, exts in categories.items():
            for ext in exts:
                self.ext_to_category[ext.lower()] = category
        super().__init__()

    def on_modified(self, event):
        # Triggered when a file is modified/created
        if not event.is_directory:
            self.process_file(Path(event.src_path))
            
    def on_created(self, event):
        if not event.is_directory:
            self.process_file(Path(event.src_path))

    def process_file(self, file_path):
        # Wait a bit to ensure file is completely written
        time.sleep(1)
        if not file_path.exists() or not file_path.is_file():
            return
            
        ext = file_path.suffix.lower()
        category = self.ext_to_category.get(ext, "Others")
        
        dest_dir = self.source_dir / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        dest_path = dest_dir / file_path.name
        
        # Handle duplicates
        if dest_path.exists() and dest_path != file_path:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            new_name = f"{file_path.stem}_{timestamp}{ext}"
            dest_path = dest_dir / new_name

        try:
            shutil.move(str(file_path), str(dest_path))
            logger.info(f"Moved {file_path.name} -> {category}/{dest_path.name}")
        except Exception as e:
            logger.error(f"Error moving file {file_path.name}: {e}")

class FileOrganizer:
    def __init__(self):
        conf = AppConfig.get("file_organizer", {})
        self.source_dir = conf.get("source_dir", "./downloads_monitored")
        self.categories = conf.get("categories", {})
        self.observer = Observer()
        self.is_running = False

    def start(self):
        if self.is_running:
            return
        Path(self.source_dir).mkdir(parents=True, exist_ok=True)
        event_handler = FileMoveHandler(self.source_dir, self.categories)
        self.observer.schedule(event_handler, self.source_dir, recursive=False)
        self.observer.start()
        self.is_running = True
        logger.info(f"Started monitoring '{self.source_dir}'")

    def stop(self):
        if self.is_running:
            self.observer.stop()
            self.observer.join()
            self.is_running = False
            logger.info("Stopped monitoring.")
