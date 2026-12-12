import os
import smtplib
import pandas as pd
from email.message import EmailMessage
from google import genai

# 1. Process CSV Data accurately using Pandas
def analyze_attendance(file_path="attendance.csv"):
    df = pd.read_csv(file_path)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    
    # Calculate Present count and Percentage
    df["Days_Present"] = df[days].apply(lambda row: (row == "P").sum(), axis=1)
    df["Percentage"] = (df["Days_Present"] / len(days)) * 100
    
    # Identify students below 75% attendance
    low_attendance = df[df["Percentage"] < 75][["RegNo", "Name", "Percentage"]]
    
    summary_stats = f"""
    Total Students: {len(df)}
    Class Average Attendance: {df['Percentage'].mean():.1f}%
    
    Full Data Table:
    {df.to_string(index=False)}
    
    Students Below 75% (Action Needed):
    {low_attendance.to_string(index=False) if not low_attendance.empty else "None"}
    """
    return summary_stats

# 2. Generate AI Summary Report
def generate_ai_report(stats):
    client = genai.Client()  # Uses GEMINI_API_KEY from environment
    prompt = f"""
    You are an academic/HR administrative assistant. Based on the weekly attendance data below (Monday to Friday), 
    draft a concise, professional weekly attendance report email body.
    
    Include:
    1. Overall weekly attendance summary.
    2. Day-wise trend observation (e.g., which day had the most absences).
    3. A highlighted list of students/employees with <75% attendance who need follow-up.
    
    Keep formatting clean using plain text bullet points. Do not include a subject line.
    
    Data:
    {stats}
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text

# 3. Send Email via Gmail SMTP
def send_email(report_body):
    sender = os.environ["SENDER_EMAIL"]
    password = os.environ["EMAIL_PASSWORD"]
    recipient = os.environ["RECIPIENT_EMAIL"]

    msg = EmailMessage()
    msg.set_content(report_body)
    msg["Subject"] = "Weekly Attendance Report (Monday - Friday)"
    msg["From"] = sender
    msg["To"] = recipient

    # Attach the original CSV file for reference
    with open("attendance.csv", "rb") as f:
        msg.add_attachment(f.read(), maintype="text", subtype="csv", filename="attendance.csv")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)
    print("Weekly attendance email sent successfully!")

if __name__ == "__main__":
    stats = analyze_attendance("attendance.csv")
    report = generate_ai_report(stats)
    send_email(report)

