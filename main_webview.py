import eel
import pandas as pd
import io
import base64
import sys
import os
import traceback
import ctypes

# ---------------- ERROR POPUP (EXE SAFE) ----------------
def show_error_and_exit(message):
    ctypes.windll.user32.MessageBoxW(
        0,
        message,
        "CSV File Processor - Error",
        0x10  # MB_ICONERROR
    )
    sys.exit(1)

# ---------------- INITIALIZE EEL ----------------
eel.init('web')

# ---------------- DATA PROCESSING ----------------
def process_dataframe(df):
    for index, row in df.iterrows():
        if row[0] == 'T':
            # Column J (index 9)
            raw_date = str(row[9])
            clean_date = raw_date.replace('-', '').replace('/', '')

            if len(clean_date) >= 2:
                modified_date_str = '01' + clean_date[2:]
            else:
                modified_date_str = clean_date

            df.at[index, 9] = modified_date_str

            # Swap Column N (13) and O (14)
            df.at[index, 13], df.at[index, 14] = row[14], row[13]

    return df

# ---------------- EEL EXPOSED FUNCTION ----------------
@eel.expose
def process_csv_files(files_data):
    try:
        processed_files = []

        for file_data in files_data:
            filename = file_data.get('name', 'unknown.csv')

            content = base64.b64decode(file_data['content'])
            df = pd.read_csv(io.BytesIO(content), header=None, dtype=str)

            if len(df.columns) < 15:
                raise Exception(
                    f"File '{filename}' must contain at least 15 columns."
                )

            df = process_dataframe(df)

            output = io.StringIO()
            df.to_csv(output, index=False, header=False)

            encoded_content = base64.b64encode(
                output.getvalue().encode('utf-8')
            ).decode('utf-8')

            processed_files.append({
                'name': f"processed_{filename}",
                'content': encoded_content
            })

        return {
            'success': True,
            'message': f"Successfully processed {len(processed_files)} file(s)",
            'files': processed_files
        }

    except Exception as e:
        return {
            'success': False,
            'message': str(e),
            'files': []
        }

# ---------------- APPLICATION START ----------------
if __name__ == '__main__':

    # Detect PyInstaller environment
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
        os.chdir(base_path)

    # Validate web folder
    if not os.path.exists('web'):
        show_error_and_exit(
            "'web' folder not found.\n\n"
            "Create a folder named 'web' and place index.html inside it."
        )

    if not os.path.exists('web/index.html'):
        show_error_and_exit(
            "'web/index.html' not found.\n\n"
            "Please place index.html inside the 'web' folder."
        )

    # ---------------- START EEL ----------------
    try:
        eel.start(
            'index.html',
            size=(900, 700),
            mode='chrome-app',
            close_callback=lambda *args: None
        )

    except Exception:
        try:
            eel.start(
                'index.html',
                size=(900, 700),
                mode='chrome',
                close_callback=lambda *args: None
            )
        except Exception:
            try:
                eel.start(
                    'index.html',
                    size=(900, 700),
                    mode='edge',
                    close_callback=lambda *args: None
                )
            except Exception:
                eel.start(
                    'index.html',
                    size=(900, 700),
                    mode=None,
                    close_callback=lambda *args: None
                )
