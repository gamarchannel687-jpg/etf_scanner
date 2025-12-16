
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import yaml
import os

def load_config():
    config_path = "C:/Users/pawan/etf_scanner/config/settings.yaml"
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}

def log_message(msg, level="INFO"):
    print(f"{level}: {msg}")
