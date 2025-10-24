from openpyxl import load_workbook
from io import BytesIO
from .encryption import encrypt_aes, encrypt_des, encrypt_rc4

def extract_excel_data(file_stream):
    wb = load_workbook(file_stream)
    data = {}
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        sheet_data = []
        for row in ws.iter_rows(values_only=True):
            sheet_data.append(row)
        data[sheet] = sheet_data
    return data

def encrypt_excel_content(data, algorithm):
    import json
    json_data = json.dumps(data).encode('utf-8')
    if algorithm == 'AES':
        return encrypt_aes(json_data)
    elif algorithm == 'DES':
        return encrypt_des(json_data)
    elif algorithm == 'RC4':
        return encrypt_rc4(json_data)