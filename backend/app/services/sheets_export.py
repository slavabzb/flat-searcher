from datetime import datetime

from app.models import Flat
from app.google_sheets_client import (
    authenticate,
    create_spreadsheet,
    write_rows,
    get_spreadsheet_url,
    format_header_row,
)


class SheetsExporter:
    """Exports flat search results to Google Sheets."""

    def export(
        self,
        flats: list[tuple[Flat, float]],
        spreadsheet_name: str | None = None,
    ) -> str:
        """
        Export flats to a Google Sheet.

        Args:
            flats: List of (Flat, score) tuples, ranked
            spreadsheet_name: Optional name for the spreadsheet

        Returns:
            URL of the created spreadsheet
        """
        if not spreadsheet_name:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            spreadsheet_name = f"Flat Search Results - {timestamp}"

        # Create new spreadsheet
        sheet_id = create_spreadsheet(spreadsheet_name)

        # Set up headers
        headers = [
            "Rank",
            "Score",
            "Source",
            "Price",
            "Rooms",
            "Area (m²)",
            "Floor",
            "Address",
            "Metro",
            "Metro Distance (min)",
            "URL",
        ]

        # Build rows with flat data
        rows = [headers]
        for rank, (flat, score) in enumerate(flats, 1):
            floor_str = f"{flat.floor}/{flat.total_floors}" if flat.floor else ""
            rows.append([
                rank,
                round(score, 1),
                flat.source.capitalize(),
                flat.price,
                flat.rooms if flat.rooms is not None else "",
                flat.area if flat.area else "",
                floor_str,
                flat.address,
                flat.metro_station or "",
                flat.metro_distance_min if flat.metro_distance_min is not None else "",
                flat.url,
            ])

        # Write all rows at once
        write_rows(sheet_id, "Results", rows)

        # Format header row and freeze
        format_header_row(sheet_id, "Results")

        return get_spreadsheet_url(sheet_id)
