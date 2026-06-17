from database import get_all_students, get_placement

def get_eligible_students(placement_id):
    """
    Rule-based eligibility check.
    Returns list of student dictionaries that meet all criteria.
    """
    placement = get_placement(placement_id)
    if not placement:
        return []

    # Unpack placement details
    (pid, company, role, req_cgpa, req_skills, depts, date, venue, reg_link) = placement
    req_skills_list = [s.strip().lower() for s in req_skills.split(',')] if req_skills else []
    depts_list = [d.strip().lower() for d in depts.split(',')] if depts else []

    all_students = get_all_students()
    eligible = []

    for student in all_students:
        sid, name, email, cgpa, dept, skills_str = student
        # Convert student skills to list
        student_skills = [s.strip().lower() for s in skills_str.split(',')] if skills_str else []

        # Apply rules
        # 1. CGPA check
        if cgpa < req_cgpa:
            continue
        # 2. Department filter (if specified)
        if depts_list and dept.lower() not in depts_list:
            continue
        # 3. Skills match (at least one required skill present)
        if req_skills_list:
            # Check if any required skill is in student's skills
            if not any(skill in student_skills for skill in req_skills_list):
                continue

        # All criteria passed
        eligible.append({
            'id': sid,
            'name': name,
            'email': email,
            'cgpa': cgpa,
            'department': dept,
            'skills': skills_str
        })

    return eligible