QUESTION_BANK = [
    {"category": "Behavioral", "text": "Tell me about a time you faced a significant challenge at work or school."},
    {"category": "Behavioral", "text": "Describe a situation where you had to learn something new very quickly."},
    {"category": "Leadership", "text": "Tell me about a time you led a team through a difficult project."},
    {"category": "Leadership", "text": "Describe a time you had to motivate someone who was underperforming."},
    {"category": "Conflict", "text": "Tell me about a disagreement you had with a coworker or teammate and how you resolved it."},
    {"category": "Conflict", "text": "Describe a time you received harsh criticism. How did you respond?"},
    {"category": "Failure", "text": "Tell me about a time you failed at something. What did you learn?"},
    {"category": "Failure", "text": "Describe a mistake you made on a project and how you handled it."},
    {"category": "Teamwork", "text": "Tell me about a time you worked with a difficult team member."},
    {"category": "Teamwork", "text": "Describe a project where collaboration was essential to success."},
    {"category": "Time Management", "text": "Tell me about a time you had to manage multiple deadlines at once."},
    {"category": "Time Management", "text": "Describe how you prioritize tasks when everything feels urgent."},
    {"category": "Strengths & Weaknesses", "text": "What is your greatest strength, and how has it helped you succeed?"},
    {"category": "Strengths & Weaknesses", "text": "What is a weakness you're actively working to improve?"},
    {"category": "Career Goals", "text": "Where do you see yourself in five years?"},
    {"category": "Career Goals", "text": "Why do you want to work in this field?"},
    {"category": "Initiative", "text": "Tell me about a time you identified a problem before anyone asked you to fix it."},
    {"category": "Initiative", "text": "Describe a time you went beyond your assigned responsibilities."},
    {"category": "Adaptability", "text": "Tell me about a time plans changed suddenly and how you adjusted."},
    {"category": "Adaptability", "text": "Describe a time you had to work with limited resources or information."},
]


def seed(db):
    questions = db["questions"]
    if questions.count_documents({}) > 0:
        return
    for i, q in enumerate(QUESTION_BANK):
        q = dict(q)
        q["_id"] = f"q{i+1:03d}"
        questions.insert_one(q)
