import cv2
import pickle
import face_recognition
import numpy as np
import smtplib
import os
import threading
import time
import tkinter as tk
from tkinter import Label, Entry, Button
from email.message import EmailMessage
from PIL import Image, ImageTk
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email import encoders

# min_pulse_width=0.0006: This sets the minimum pulse width sent to the servo, in seconds. In this case, 0.0006 seconds = 600 microseconds. 
# This usually corresponds to one extreme of the servo's motion (e.g., -90°).

# max_pulse_width=0.0023: This sets the maximum pulse width, in seconds. Here it's 0.0023 seconds = 2300 microseconds. 
# This usually corresponds to the other extreme of the motion (e.g., +90°).

# Why min_pulse_width and max_pulse_width matter:
# Servo motors are controlled by PWM (Pulse Width Modulation) signals. Different pulse widths rotate the servo to different angles. 

from gpiozero import AngularServo
SERVO_PIN = 24  # GPIO pin for Servo 1
servo = AngularServo(SERVO_PIN, min_pulse_width=0.0006, max_pulse_width=0.0023)


# Configuration
ENCODING_FILE = '/home/pi/project/HAS_Web_App/EncodeFile.p'
DB_DIR = '/home/pi/project/HAS_Web_App/DB'
log_path = '/home/pi/project/HAS_Web_App/log.txt'
log_dir = '/home/pi/project/HAS_Web_App/log'

EMAIL_COOLDOWN = 10
last_email_time = 0
#Email Alert Configuration
GMAIL_USERNAME= "pratiktuptewar@gmail.com"  # Replace with sender's email address
RECIPIENT_EMAIL = "tuptewarpratik@gmail.com"  # Replace with receiver's email address
GMAIL_PASSWORD = 'krjm tsur jkhh vxvh'#create app password by going to google account settings and by searching app password
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

#IMAGE_SAVE_PATH = "C:/Users/Admin/Downloads/HAS_WEB_APP/log/Unknown_in.jpg"
IMAGE_SAVE_PATH = "/home/pi/project/HAS_Web_App/log/Unknown_in.jpg"  # var to save the received image
event_lock = threading.Lock()

# Load Encodings
if os.path.exists(ENCODING_FILE):
    with open(ENCODING_FILE, 'rb') as file:
        encodeListKnownWithIds = pickle.load(file)
    encodeListKnown, studentIds = encodeListKnownWithIds
else:
    encodeListKnown, studentIds = [], []

# Tkinter Setup
root = tk.Tk()
root.title("Home Authentication System")
root.geometry("800x600")


def send_email_alert(subject, body, image_path):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USERNAME
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # Attach the image
    with open(image_path, "rb") as attachment:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(image_path)}")
        msg.attach(part)

    # Send the email
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(GMAIL_USERNAME, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USERNAME, RECIPIENT_EMAIL, msg.as_string())
        server.quit()
        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

def recognize(frame):
    embeddings_unknown = face_recognition.face_encodings(frame)
    if not embeddings_unknown:
        return 'no_person_found'
    for encodeFace in embeddings_unknown:
        matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
        matchIndex = np.argmin(faceDis)
        if matches[matchIndex] and faceDis[matchIndex] <= 0.5:
            return studentIds[matchIndex]
    return 'unknown_person'

def capture_and_recognize():
    ret, frame = cap.read()
    if ret:
        name = recognize(frame)
        if name == 'no_person_found':
            status_label.config(text="No face detected.", fg="red")
        elif name == 'unknown_person':
            cv2.imwrite(os.path.join(log_dir, 'Unknown_in.jpg'), frame)
            send_email_alert(
                        "Intruder Alert!",
                        "Unknown person detected at the door. Please check the attached image.",
                        IMAGE_SAVE_PATH
                    )
            status_label.config(text="Unknown face detected! Alert sent.", fg="red")
        else:
            status_label.config(text=f"Door Opened, Welcome {name}!", fg="green")
            cv2.imwrite(os.path.join(log_dir, f'{name}_in.jpg'), frame)
            servo.angle = -90
            time.sleep(5)
            servo.angle = 0
            time.sleep(0.1)
            with open(log_path, 'a') as log_file:
                log_file.write(f'{name},{time.strftime("%Y-%m-%d %H:%M:%S")},in\n')
    root.after(5000, capture_and_recognize)

def show_camera():
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        video_label.imgtk = imgtk
        video_label.configure(image=imgtk)
    video_label.after(30, show_camera)

def activate_servo():
    print("Servo Activated! Door Opened.")
    servo.angle = -90
    time.sleep(5)
    servo.angle = 0
    time.sleep(0.1)
    status_label.config(text="Door Opened, Welcome", fg="green")

print("Setting servo1 to default position")
servo.angle = 0

# Starting the camera
cap = cv2.VideoCapture(0)

video_label = Label(root)
video_label.pack()
status_label = Label(root, text="Initializing...", font=("Arial", 16))
status_label.pack()
servo_button = Button(root, text="Open Door", command=activate_servo, font=("Arial", 14), bg="blue", fg="white")
servo_button.pack()

capture_and_recognize()
show_camera()
root.mainloop()
cap.release()
cv2.destroyAllWindows()