from pathlib import Path
import os

DATA_ROOT = Path(os.getenv("DATA_ROOT", "./data")).resolve()
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "8"))
APP_TITLE = os.getenv("APP_TITLE", "Tower")
