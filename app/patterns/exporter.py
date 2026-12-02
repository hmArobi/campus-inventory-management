import csv
import io
import json


# Strategy interface
class ExportStrategy:
    def export(self, products):
        raise NotImplementedError


# Concrete Strategy 1
class CSVExportStrategy(ExportStrategy):
    def export(self, products):
        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["id", "name", "sku", "quantity", "min_stock"]
        )
        writer.writeheader()
        writer.writerows(products)
        return output.getvalue()


# Concrete Strategy 2
class JSONExportStrategy(ExportStrategy):
    def export(self, products):
        return json.dumps(products, indent=4, default=str)


# Factory pattern
class ExporterFactory:
    @staticmethod
    def create_exporter(file_type):
        strategies = {
            "csv": CSVExportStrategy,
            "json": JSONExportStrategy
        }

        exporter_class = strategies.get(file_type.lower())

        if not exporter_class:
            raise ValueError("Unsupported export format")

        return exporter_class()