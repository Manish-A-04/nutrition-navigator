import os
import logging

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(PROJECT_ROOT, "data")

RAW_DATA_FILENAME = "usda_foods_raw.csv"
RAW_DATA_PATH = os.path.join(DATA_DIR , RAW_DATA_FILENAME)

PREPROCESSED_DATA_FILENAME = "usda_foods_processed.csv"
PREPROCESSED_DATA_PATH = os.path.join(DATA_DIR ,  PREPROCESSED_DATA_FILENAME )

CLUSTERED_DATA_FILENAME = "usda_foods_clustered.csv"
CLUSTERED_DATA_PATH = os.path.join(DATA_DIR , CLUSTERED_DATA_FILENAME)

VISUALS_DIR = os.path.join(PROJECT_ROOT, "visualizations")

LOGS_DIR = os.path.join(PROJECT_ROOT , "logs")
LOG_FILE = os.path.join(LOGS_DIR , "trace.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO, 
    format="%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
)

logger = logging.getLogger("nutrition")
