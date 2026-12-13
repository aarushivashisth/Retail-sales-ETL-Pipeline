"""Stream events to a local CSV, retaining only counts in memory."""
import csv
from collections import Counter

KEYS = ["source_id", "source_sheet", "excel_row", "Invoice", "StockCode"]


class Audit:
    def __init__(self, stream):
        self.writer = csv.writer(stream)
        self.writer.writerow(KEYS + ["rule", "issue", "kind", "reason", "action", "original", "corrected"])
        self.counts = Counter()
        self.rows = {}

    def record(self, frame, mask, rule, issue, reason, action, original, corrected=None,
               kind="classification"):
        """Use column names for event values. A missing corrected column stays blank."""
        columns = KEYS + [original]
        if corrected:
            columns.append(corrected)
        selected = frame.loc[mask, columns]
        self.counts[rule, issue] += len(selected)
        for row in selected.itertuples(index=False, name=None):
            self.writer.writerow((*row[:5], rule, issue, kind, reason, action,
                                  row[5], row[6] if corrected else ""))

    @property
    def rejected(self):
        return self.counts["R1", "duplicate"] + self.counts["R5", "negative price"]
