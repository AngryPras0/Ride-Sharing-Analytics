"""Profile every populated cell of the supplied workbook; leave the source untouched."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/RIDE_SHARING_DATA.xlsx"
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
z = ZipFile(SOURCE)
strings = ["".join(si.itertext()) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
names = ["Rides", "Drivers", "Users", "Payments", "SupportTickets"]

def idx(ref):
	return sum((ord(c) - 64) * 26**k for k, c in enumerate(re.match(r"[A-Z]+", ref)[0][::-1])) - 1

def cell(c):
	v = c.find("x:v", NS)
	return None if v is None else strings[int(v.text)] if c.get("t") == "s" else v.text

tables = {}
for i, name in enumerate(names, 1):
	xml = ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
	rows = [{idx(c.get("r")): cell(c) for c in row.findall("x:c", NS)} for row in xml.findall(".//x:sheetData/x:row", NS)]
	frame = pd.DataFrame(rows).sort_index(axis=1)
	frame.columns = frame.iloc[0]
	frame = frame.iloc[1:].reset_index(drop=True)
	tables[name] = frame
	print("\n###", name, frame.shape, "duplicate rows:", frame.duplicated().sum())
	for col in frame.columns:
		s = frame[col]
		print(col, "null", s.isna().sum(), "unique", s.nunique(), "top", s.value_counts().head(5).to_dict())
		n = pd.to_numeric(s, errors="coerce")
		if n.notna().any(): print("numeric count/min/max", n.count(), n.min(), n.max())
