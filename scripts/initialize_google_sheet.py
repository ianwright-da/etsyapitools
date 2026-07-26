#!/usr/bin/env python3
from etsy_pipeline.config import Settings
from etsy_pipeline.sheets.client import service
s=Settings();api=service(s.google_service_account_json.get_secret_value());meta=api.spreadsheets().get(spreadsheetId=s.google_sheets_spreadsheet_id.get_secret_value()).execute();print(f"Accessible spreadsheet: {meta.get('properties',{}).get('title','(untitled)')}")
