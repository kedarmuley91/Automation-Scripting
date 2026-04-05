import yaml
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / 'configs' / 'config.yaml'

def load_config():
    """Load configuration from YAML file."""
    if not CONFIG_PATH.exists():
        # Load default config if specific setup needed, or just return empty
        return {}
    with open(CONFIG_PATH, 'r') as file:
        return yaml.safe_load(file)

def get_config():
    """Retrieve the global app configuration."""
    return load_config()

# Global configuration variable accessible by all modules
AppConfig = get_config()
