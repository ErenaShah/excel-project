from flask import Flask, request, send_file
from flask_cors import CORS
import pandas as pd
import io
import zipfile
from datetime import datetime

app = Flask(__name__)
CORS(app)

def process_dataframe(df):
    """Process a single dataframe with the required transformations"""
    # Iterate through rows
    for index, row in df.iterrows():
        if row[0] == 'T':
            # --- Logic 1: Process Column J (Index 9) ---
            raw_date = str(row[9])
            print(f"Row {index} - Original value in column J: '{raw_date}'")
            
            # Remove all hyphens and slashes first
            clean_date = raw_date.replace('-', '').replace('/', '')
            print(f"Row {index} - After removing - and /: '{clean_date}'")
            
            # Replace first two characters with '01'
            if len(clean_date) >= 2:
                modified_date_str = '01' + clean_date[2:]
            else:
                modified_date_str = clean_date
            
            print(f"Row {index} - Final value: '{modified_date_str}'")
            
            # Store as string (not converting to int to preserve leading zeros)
            df.at[index, 9] = modified_date_str

            # --- Logic 2: Exchange Column N (13) and O (14) ---
            val_n = row[13]
            val_o = row[14]
            
            df.at[index, 13] = val_o
            df.at[index, 14] = val_n
    
    return df

@app.route('/upload', methods=['POST'])
def upload_file():
    # Get all files from the request
    files = request.files.getlist('files')
    
    if not files or len(files) == 0:
        return 'No files uploaded', 400
    
    # Check if any file is actually selected
    if all(file.filename == '' for file in files):
        return 'No selected files', 400

    try:
        processed_files = []
        
        # Process each file
        for file in files:
            if file.filename == '':
                continue
                
            # Read the CSV file with all columns as strings to prevent automatic type conversion
            df = pd.read_csv(file, header=None, dtype=str)
            
            # Process the dataframe
            df = process_dataframe(df)
            
            # Save processed data to buffer
            output = io.StringIO()
            df.to_csv(output, index=False, header=False)
            output.seek(0)
            
            processed_files.append({
                'filename': f"processed_{file.filename}",
                'content': output.getvalue()
            })
        
        # If only one file, return it directly
        if len(processed_files) == 1:
            mem = io.BytesIO()
            mem.write(processed_files[0]['content'].encode('utf-8'))
            mem.seek(0)
            
            return send_file(
                mem,
                mimetype='text/csv',
                as_attachment=True,
                download_name=processed_files[0]['filename']
            )
        
        # If multiple files, create a zip file
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_data in processed_files:
                zip_file.writestr(file_data['filename'], file_data['content'])
        
        zip_buffer.seek(0)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"processed_files_{timestamp}.zip"
        )

    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(debug=True, port=51298)