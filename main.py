import argparse
import traceback
import time
from config.settings import setup_logger
from pipeline.validation_pipeline import ValidationPipeline


# =======================
# Argument Parsing
# =======================
def parse_args():
    parser = argparse.ArgumentParser(
        description="Run Validation Pipeline"
    )
    parser.add_argument(
        "input_path",
        help="Path to input .7z file"
    )
    return parser.parse_args()


# =======================
# Main Entry
# =======================
def main():

    args = parse_args()

    # Setup logger (creates logs subfolder automatically)
    logger = setup_logger(args.input_path)

    start_time = time.time()

    try:
        logger.info("Initializing Validation Pipeline...")

        pipeline = ValidationPipeline(
            input_path=args.input_path,
            logger=logger
        )

        pipeline.run()

        end_time = time.time()
        total_time = round(end_time - start_time, 2)

        logger.info("======================================")
        logger.info("Validation Pipeline Completed Successfully")
        logger.info(f"Total runtime: {total_time} seconds")
        logger.info("======================================")

    except Exception as e:
        end_time = time.time()
        total_time = round(end_time - start_time, 2)

        logger.error("======================================")
        logger.error("Validation Pipeline Failed")
        logger.error(f"Total runtime before failure: {total_time} seconds")
        logger.error(f"Error: {e}")
        logger.error(traceback.format_exc())
        logger.error("======================================")


if __name__ == "__main__":
    main()