from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
import os
import subprocess
from flask_cors import CORS
import traceback
import re
import numpy as np
import math

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
EXECUTABLE_DIR = os.path.join(PROJECT_ROOT, 'executable', 'cpp')
SERIALIZED_DIR = os.path.join(PROJECT_ROOT, 'executable', 'serialized')
DATA_DIR = os.path.join(PROJECT_ROOT, 'executable', 'data')

os.makedirs(SERIALIZED_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

ATTENDANCE_COLS = ['maths', 'english', 'chemistry', 'physics', 'datastructure']
MAX_TOTAL_SCORE = len(ATTENDANCE_COLS) * 100

try:
    students_df = pd.read_csv(os.path.join(DATA_DIR, 'students.csv'), dtype={'student_id': str})
    attendance_df = pd.read_csv(os.path.join(DATA_DIR, 'attendance.csv'), dtype={'student_id': str})
    
    # FIX 1: Calculate Total Attendance as a rounded percentage (0-100)
    attendance_df[ATTENDANCE_COLS] = attendance_df[ATTENDANCE_COLS].apply(pd.to_numeric, errors='coerce')
    total_valid_attendance = attendance_df[ATTENDANCE_COLS].sum(axis=1)
    
    # Calculate percentage and round it to the nearest integer for use as the AVL key
    attendance_df['total_attendance'] = ((total_valid_attendance / MAX_TOTAL_SCORE) * 100).round().astype('Int64')
    
except FileNotFoundError:
    students_df = pd.DataFrame(columns=['student_id', 'name', 'rn', 'facial_vector'])
    attendance_df = pd.DataFrame(columns=[
        'student_id', 'name', 'maths', 'english', 'chemistry',
        'physics', 'datastructure', 'total_attendance'
    ])

def create_avl_tree_for_subject(subject):
    subject_data = attendance_df[['student_id', subject]].dropna(subset=[subject])
    serialized_filename = os.path.join(SERIALIZED_DIR, f"{subject}.dat")
    command = ['./create_avl', serialized_filename]

    input_lines = []
    for _, row in subject_data.iterrows():
        # FIX 2: Round the float value to the nearest integer before conversion for C++
        val = int(round(row.get(subject, 0)))
        sid = str(row.get('student_id', '')).strip()
        input_lines.append(f"{val} {sid}\n")

    input_str = ''.join(input_lines)
    try:
        subprocess.run(command, input=input_str.encode(), cwd=EXECUTABLE_DIR,
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception:
        pass

subjects = ATTENDANCE_COLS + ['total_attendance']
for subject in subjects:
    create_avl_tree_for_subject(subject)

try:
    subprocess.run(['./create_trie'], cwd=EXECUTABLE_DIR,
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
except Exception:
    pass

app = Flask(__name__, static_folder='frontend', static_url_path='/')
CORS(app)

@app.route('/')
def home():
    return send_from_directory('frontend', 'attendance.html')

@app.route('/add_student', methods=['POST'])
def add_student():
    global students_df, attendance_df
    try:
        name = request.form.get('name', '').strip()
        rn = request.form.get('rn', '').strip()
        student_id_raw = request.form.get('student_id', '')
        student_id = str(student_id_raw).strip()

        if not student_id or not name:
            return jsonify({'status': 'error', 'message': 'Name and student_id are required'}), 400

        face_vector_str = "N/A"
        new_student_row = pd.DataFrame({
            'student_id': [student_id],
            'name': [name],
            'rn': [rn],
            'facial_vector': [face_vector_str]
        })
        students_df = pd.concat([students_df, new_student_row], ignore_index=True)
        students_df.to_csv(os.path.join(DATA_DIR, 'students.csv'), index=False)

        try:
            subprocess.run(['./insert_trie', name, student_id],
                           cwd=EXECUTABLE_DIR, check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except Exception:
            pass

        new_attendance_row = pd.DataFrame({
            'student_id': [student_id],
            'name': [name],
            'maths': [np.nan],
            'english': [np.nan],
            'chemistry': [np.nan],
            'physics': [np.nan],
            'datastructure': [np.nan],
            'total_attendance': [np.nan]
        })
        attendance_df = pd.concat([attendance_df, new_attendance_row], ignore_index=True)
        attendance_df.to_csv(os.path.join(DATA_DIR, 'attendance.csv'), index=False)

        return jsonify({
            'status': 'success',
            'message': 'Student added successfully'
        })

    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({
            'status': 'error',
            'message': str(e),
            'trace': tb
        }), 500

@app.route('/get_attendance', methods=['GET'])
def get_attendance():
    try:
        data = attendance_df.replace({np.nan: None}).to_dict(orient='records')
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({'status': 'error', 'message': str(e), 'trace': tb}), 500


@app.route('/search_students', methods=['POST'])
def search_students():
    try:
        query = request.values.get('query') or (request.get_json(silent=True) or {}).get('query', '')
        if not query:
            return jsonify({'status': 'error', 'message': 'Query is required'}), 400

        result = subprocess.run(
            ['./search_trie', query],
            cwd=EXECUTABLE_DIR,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        stdout = (result.stdout or "").strip()
        ids = stdout.strip().split()
        if '-1' in ids:
            ids.remove('-1')
            
        matches = attendance_df[attendance_df['student_id'].astype(str).isin(ids)].replace({np.nan: None}).to_dict(orient='records')

        return jsonify({'status': 'success', 'data': matches})
    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({'status': 'error', 'message': str(e), 'trace': tb}), 500


@app.route('/threshold_attendance', methods=['POST'])
def threshold_attendance():
    try:
        subject = request.values.get('subject') or (request.get_json(silent=True) or {}).get('subject')
        threshold = request.values.get('threshold') or (request.get_json(silent=True) or {}).get('threshold')
        direction = request.values.get('direction') or (request.get_json(silent=True) or {}).get('direction')

        if not all([subject, threshold, direction]):
            return jsonify({'status': 'error', 'message': 'All fields required: subject, threshold, direction'}), 400

        dat_file = os.path.join(SERIALIZED_DIR, f"{subject}.dat")

        result = subprocess.run(
            ['./threshold', dat_file, str(threshold), str(direction)],
            cwd=EXECUTABLE_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode != 0:
            stderr_output = result.stderr or "Unknown C++ error."
            return jsonify({
                'status': 'error', 
                'message': 'C++ executable failed (Exit Code 1).',
                'detail': stderr_output.strip(),
                'trace': traceback.format_exc()
            }), 500

        stdout = (result.stdout or "").strip()
        ids = []

        if stdout and stdout != '-1':
            ids = [id_str for id_str in stdout.splitlines() if id_str.strip()]
        
        matches = attendance_df[attendance_df['student_id'].astype(str).isin(ids)].replace({np.nan: None}).to_dict(orient='records')

        return jsonify({'status': 'success', 'data': matches})

    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({'status': 'error', 'message': str(e), 'trace': tb}), 500


@app.route('/optimal_assignment', methods=['POST'])
def optimal_assignment():
    try:
        min_raw = request.values.get('minThreshold') or (request.get_json(silent=True) or {}).get('minThreshold')
        slot_raw = request.values.get('slotCount') or (request.get_json(silent=True) or {}).get('slotCount')

        if min_raw is None or str(min_raw).strip() == "":
            min_raw = 60
        if slot_raw is None or str(slot_raw).strip() == "":
            slot_raw = 1

        minThreshold = int(float(min_raw))
        slotCount = int(float(slot_raw))

    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({'status': 'error', 'message': 'Invalid input', 'detail': str(e), 'trace': tb}), 400

    try:
        low_df_working = attendance_df.dropna(subset=['total_attendance'])
        
        low_df = low_df_working[low_df_working['total_attendance'].astype(float) < minThreshold]

        if low_df.empty:
            return jsonify({'status': 'ok', 'data': [], 'message': 'No students below threshold'})

        student_ids = low_df['student_id'].astype(str).tolist()
        slot_ids = [f"slot{i}" for i in range(1, slotCount + 1)]

        exec_path = os.path.join(EXECUTABLE_DIR, 'hk_matcher')
        if not os.path.isfile(exec_path):
            return jsonify({'status': 'error', 'message': f'hk_matcher not found at {exec_path}'}), 500

        N = len(student_ids)
        M = len(slot_ids)

        cmd = [exec_path, str(N), str(M)]
        for s in student_ids:
            for t in slot_ids:
                cmd.append(str(s))
                cmd.append(str(t))

        proc = subprocess.run(cmd, cwd=EXECUTABLE_DIR,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        if proc.returncode != 0:
            stderr = proc.stderr or ""
            tb = traceback.format_exc()
            return jsonify({'status': 'error', 'message': 'hk_matcher failed', 'stderr': stderr, 'trace': tb}), 500

        out = (proc.stdout or "").strip()
        if out in ["", "0"]:
            return jsonify({'status': 'ok', 'data': [], 'message': 'No assignments'})

        assignments = []
        for line in out.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2:
                assignments.append({'student_id': parts[0], 'slot_id': parts[1]})

        return jsonify({'status': 'ok', 'data': assignments})

    except Exception as e:
        tb = traceback.format_exc()
        return jsonify({'status': 'error', 'message': str(e), 'trace': tb}), 500


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5050)