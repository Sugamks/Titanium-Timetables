from io import BytesIO

from openpyxl import load_workbook

from app.services.reports import timetable_report_xlsx


def test_xlsx_puts_periods_in_rows_and_days_in_columns():
    data = {
        "version": {"timetable": "Main"},
        "days": [{"id": "d1", "name": "Monday"}, {"id": "d2", "name": "Tuesday"}],
        "periods": [
            {"id": "p1", "name": "Period 1", "period_type": "teaching", "start_time": "08:00"},
            {"id": "p2", "name": "Lunch Break", "period_type": "lunch_break", "start_time": "08:40"},
            {"id": "p3", "name": "Period 2", "period_type": "teaching", "start_time": "09:20"},
        ],
        "sections": [
            {
                "name": "GRADE 1A",
                "cells": {
                    "d1|p1": [{"subject": "MATHS", "short": "MAT", "teacher": "ADA", "color": "#336699"}],
                    "d2|p3": [{"subject": "ENGLISH", "short": "ENG", "teacher": "ADA", "color": "#993333"}],
                },
            }
        ],
        "teachers": [],
        "subjects": [],
        "rooms": [],
    }
    wb = load_workbook(BytesIO(timetable_report_xlsx(data, view="section")))
    ws = wb.active
    assert ws["A3"].value == "Period"
    assert ws["B3"].value == "Monday"
    assert ws["C3"].value == "Tuesday"
    assert "Period 1" in str(ws["A4"].value)
    assert "MATHS" in str(ws["B4"].value)
    assert "Lunch" in str(ws["A5"].value) or "lunch" in str(ws["B5"].value).lower()
