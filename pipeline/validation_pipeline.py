import os
from .processing import process_raw_data
from .aggregation import aggregate_rolling_periods


class ValidationPipeline:

    def __init__(self, input_path, logger):
        self.input_path = input_path
        self.logger = logger
        self.base_path = os.path.dirname(input_path)
        self.arp = os.path.splitext(os.path.basename(input_path))[0]

        self.validation_raw = None
        self.geog_data = None
        self.filtered_prod = None
        self.final_results = None

    def run(self):
        self.logger.info(f"Starting validation for {self.input_path}")

        self.extract()
        self.aggregate()
        self.save_outputs()

        self.logger.info("Validation pipeline completed successfully.")

    # =====================
    # Step 1: Extract
    # =====================
    def extract(self):
        self.logger.info("Extracting raw data...")
        self.validation_raw, self.geog_data, self.filtered_prod = process_raw_data(self.input_path)

    # =====================
    # Step 2: Aggregate
    # =====================
    def aggregate(self):
        self.logger.info("Aggregating rolling periods...")
        self.final_results = aggregate_rolling_periods(
            self.validation_raw,
            self.geog_data
        )

    # =====================
    # Step 3: Save
    # =====================
    def save_outputs(self):

        if self.filtered_prod is not None:
            output_file = self._generate_output("Prodid check")
            self.filtered_prod.to_csv(output_file, index=False)
            self.logger.info(f"Prodid check saved: {output_file}")
        else:
            self.logger.warning("No filtered prodid data.")

        if self.final_results is not None:
            output_file = self._generate_output("Validation Data")
            self.final_results.to_csv(output_file, index=False)
            self.logger.info(f"Validation data saved: {output_file}")
        else:
            self.logger.warning("No validation results.")

    # =====================
    # Utility
    # =====================
    def _generate_output(self, suffix):
        filename = f"{self.arp} {suffix}.csv"
        return os.path.join(self.base_path, filename)