from typing import Protocol
import json

# 1. Define the Strategy Protocol:
#    Must have a method `export(self, data: list[dict]) -> str`
class ExportStrategy(Protocol):
    def export(self, data:list[dict]) -> str: pass
        


# 2. Implement 3 simple strategies (1–2 lines of logic each):
#    - JSONStrategy: returns str(data) (or json.dumps(data))
#    - CSVStrategy: returns comma-separated lines
#    - MarkdownStrategy: returns bullet points like "- {'name': 'Alice', ...}"
class JSONStrategy:
    def export(self, data:list[dict]):
        return json.dumps(data, indent=2)


class CSVStrategy:
    def export(self, data:list[dict]):
        if not data:
            return ""
        headers = data[0].keys()
        lines = [",".join(headers)]
        for row in data:
            lines.append(",".join(str(row[h]) for h in headers))
        return "\n".join(lines)


class MarkdownStrategy:
    def export(self, data:list[dict]):
        return "\n".join(f"- {json.dumps(row)}" for row in data)


# 3. Refactor ReportExporter (The Context) to accept and swap strategies:
class ReportExporter:
    def __init__(self, strategy: ExportStrategy) -> None:
        self.strategy = strategy

    def generate(self, data: list[dict]) -> str:
        return self.strategy.export(data)


# --- Test It ---
if __name__ == "__main__":
    users = [{"name": "Alice", "role": "Admin"}, {"name": "Bob", "role": "User"}]

    exporter = ReportExporter(JSONStrategy())
    print("JSON:\n", exporter.generate(users))

    exporter.strategy = MarkdownStrategy()
    print("\nMarkdown:\n", exporter.generate(users))

    exporter.strategy = CSVStrategy()
    print("\nCSV:\n", exporter.generate(users))
