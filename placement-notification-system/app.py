from flask import Flask, request, jsonify, render_template, redirect, url_for
from database import init_db, add_student, add_placement, get_all_students, log_notification
from ai_engine import get_eligible_students
from email_sender import send_placement_email
import os
app = Flask(__name__)

# Initialize database on startup
init_db()

# -------------------- Frontend Routes --------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add-student')
def add_student_form():
    return render_template('add_student.html')

@app.route('/add-placement')
def add_placement_form():
    return render_template('add_placement.html')

# -------------------- API Endpoints --------------------
@app.route('/api/students', methods=['POST'])
def api_add_student():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    cgpa = data.get('cgpa')
    department = data.get('department')
    skills = data.get('skills')  # comma-separated string
    if not all([name, email, cgpa, department]):
        return jsonify({'error': 'Missing fields'}), 400
    try:
        cgpa = float(cgpa)
    except:
        return jsonify({'error': 'Invalid CGPA'}), 400
    student_id = add_student(name, email, cgpa, department, skills)
    return jsonify({'message': 'Student added', 'id': student_id}), 201

@app.route('/api/placements', methods=['POST'])
def api_add_placement():
    data = request.json
    company = data.get('company')
    role = data.get('role')
    required_cgpa = data.get('required_cgpa')
    required_skills = data.get('required_skills', '')
    departments = data.get('departments', '')
    date = data.get('date')
    venue = data.get('venue')
    registration_link = data.get('registration_link')
    if not all([company, role, required_cgpa, date, venue, registration_link]):
        return jsonify({'error': 'Missing required fields'}), 400
    try:
        required_cgpa = float(required_cgpa)
    except:
        return jsonify({'error': 'Invalid CGPA'}), 400
    pid = add_placement(company, role, required_cgpa, required_skills, departments, date, venue, registration_link)
    return jsonify({'message': 'Placement added', 'id': pid}), 201

@app.route('/api/notify/<int:placement_id>', methods=['POST'])
def api_notify(placement_id):
    """
    Trigger eligibility check and send emails to eligible students.
    Returns summary of sent notifications.
    """
    eligible_students = get_eligible_students(placement_id)
    if not eligible_students:
        return jsonify({'message': 'No eligible students found'}), 200

    sent_count = 0
    failed_emails = []
    for student in eligible_students:
        success = send_placement_email(
            student['name'],
            student['email'],
            # We need placement details; we can fetch them again or pass from get_eligible_students
            # Better: fetch placement details inside the function, but we can also return them from ai_engine.
            # For simplicity, we'll fetch again.
        )
        # For the email, we need company, role, date, venue, reg_link. We'll get from DB.
        # We'll refactor: ai_engine returns placement info as well, or we query here.
        # Let's do a simple approach: get placement from DB.
        from database import get_placement
        placement = get_placement(placement_id)
        if not placement:
            return jsonify({'error': 'Placement not found'}), 404
        company, role, date, venue, reg_link = placement[1], placement[2], placement[6], placement[7], placement[8]  # adjust indices
        # Actually, we need to send email using these details.
        # We'll call send_placement_email again inside loop with correct params.
        # But we already have student details. Let's restructure: We'll call a helper that sends email.
        # We'll rewrite the loop below with correct data.
    # Better: rewrite logic in a separate function.
    return jsonify({'message': 'Notifications sent', 'sent': sent_count, 'failed': failed_emails})

# For cleaner code, we'll implement the notification logic inside the route.
# Let's rewrite the route:
@app.route('/api/notify/<int:placement_id>', methods=['POST'])
def api_notify(placement_id):
    from database import get_placement
    placement = get_placement(placement_id)
    if not placement:
        return jsonify({'error': 'Placement not found'}), 404

    eligible_students = get_eligible_students(placement_id)
    if not eligible_students:
        return jsonify({'message': 'No eligible students found'}), 200

    company, role, date, venue, reg_link = placement[1], placement[2], placement[6], placement[7], placement[8]
    sent_count = 0
    failed_emails = []
    for student in eligible_students:
        success = send_placement_email(
            student['name'],
            student['email'],
            company,
            role,
            date,
            venue,
            reg_link
        )
        if success:
            sent_count += 1
            log_notification(placement_id, student['id'])
        else:
            failed_emails.append(student['email'])

    return jsonify({
        'message': 'Notification process completed',
        'total_eligible': len(eligible_students),
        'sent': sent_count,
        'failed': failed_emails
    })

# Additional API to get all students (for frontend)
@app.route('/api/students', methods=['GET'])
def api_get_students():
    students = get_all_students()
    # Convert to list of dicts
    result = []
    for s in students:
        result.append({
            'id': s[0],
            'name': s[1],
            'email': s[2],
            'cgpa': s[3],
            'department': s[4],
            'skills': s[5]
        })
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)