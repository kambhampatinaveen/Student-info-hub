from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
import os

EXCEL_FILE = os.path.join(os.path.dirname(__file__), "students.xlsx")
SHEET_NAME = "Students"

HEADERS = ["ID", "Name", "Email", "Course", "PasswordHash"]

def init_excel():
    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = SHEET_NAME
        ws.append(HEADERS)
        # Set column widths a bit nicer
        widths = [12, 24, 28, 18, 64]
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        wb.save(EXCEL_FILE)

def _open():
    if not os.path.exists(EXCEL_FILE):
        init_excel()
    return load_workbook(EXCEL_FILE)

def read_students():
    wb = _open()
    ws = wb[SHEET_NAME]
    students = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        students.append({
            "id": str(row[0]) if row[0] is not None else "",
            "name": row[1] or "",
            "email": row[2] or "",
            "course": row[3] or "",
            "password_hash": row[4] or "",
        })
    return students

def get_student_by_id(student_id):
    wb = _open()
    ws = wb[SHEET_NAME]
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
        rid = row[0].value
        if str(rid) == str(student_id):
            # Build dict
            return {
                "row_index": idx,
                "id": str(row[0].value) if row[0].value is not None else "",
                "name": row[1].value or "",
                "email": row[2].value or "",
                "course": row[3].value or "",
                "password_hash": row[4].value or "",
            }
    return None

def add_student(student_id, name, email, course, password_hash):
    wb = _open()
    ws = wb[SHEET_NAME]
    ws.append([student_id, name, email, course, password_hash])
    wb.save(EXCEL_FILE)

def update_student(student_id, name=None, email=None, course=None, password_hash=None):
    wb = _open()
    ws = wb[SHEET_NAME]
    for row in ws.iter_rows(min_row=2, values_only=False):
        if str(row[0].value) == str(student_id):
            if name is not None:
                row[1].value = name
            if email is not None:
                row[2].value = email
            if course is not None:
                row[3].value = course
            if password_hash is not None:
                row[4].value = password_hash
            wb.save(EXCEL_FILE)
            return True
    return False

def delete_student(student_id):
    wb = _open()
    ws = wb[SHEET_NAME]
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(r, 1).value) == str(student_id):
            ws.delete_rows(r, 1)
            wb.save(EXCEL_FILE)
            return True
    return False