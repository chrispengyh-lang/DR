import os
import logging
from datetime import datetime


def setup_logger(input_path):
    """
    Setup logger.
    Log file will be created inside a 'logs' subfolder
    under the same directory as the input file.
    """

    # Get input directory
    base_dir = os.path.dirname(input_path)

    # Create logs folder if not exists
    log_dir = os.path.join(base_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)

    # Extract filename without extension
    arp = os.path.splitext(os.path.basename(input_path))[0]

    # Generate timestamp
    run_time = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Final log file path
    log_file = os.path.join(log_dir, f"{arp}_{run_time}.log")

    # Remove existing handlers (important for IDE reruns)
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, mode="w", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger("ValidationLogger")

    logger.info("======================================")
    logger.info("Validation Pipeline Started")
    logger.info(f"Input file: {input_path}")
    logger.info(f"Log file: {log_file}")
    logger.info("======================================")

    return logger