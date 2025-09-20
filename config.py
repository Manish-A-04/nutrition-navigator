import os
import logging

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


DATA_DIR = os.path.join(PROJECT_ROOT, "data")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR , exist_ok=True)
    
RAW_DATA_FILENAME = "usda_foods_raw.csv"
RAW_DATA_PATH = os.path.join(DATA_DIR , RAW_DATA_FILENAME)

PREPROCESSED_DATA_FILENAME = "usda_foods_processed.csv"
PREPROCESSED_DATA_PATH = os.path.join(DATA_DIR ,  PREPROCESSED_DATA_FILENAME )

CLUSTERED_DATA_FILENAME = "usda_foods_clustered.csv"
CLUSTERED_DATA_PATH = os.path.join(DATA_DIR , CLUSTERED_DATA_FILENAME)

VISUALS_DIR = os.path.join(PROJECT_ROOT, "visualizations")
if not os.path.exists(VISUALS_DIR):
    os.makedirs(VISUALS_DIR , exist_ok=True)

LOGS_DIR = os.path.join(PROJECT_ROOT , "logs")
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR , exist_ok=True)
LOG_FILE = os.path.join(LOGS_DIR , "trace.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO, 
    format="%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
)

logger = logging.getLogger("nutrition")
