import cv2
import pickle
import face_recognition
import numpy as np
import smtplib
import os
import threading
import time
import tkinter as tk
from tkinter import Label, Entry, Button, Toplevel
from email.message import EmailMessage
from PIL import Image, ImageTk
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email import encoders

# Configuration
ENCODING_FILE = '/home/pi/project/HAS_Web_App/EncodeFile.p'
DB_DIR = '/home/pi/project/HAS_Web_App/DB'

class HomeAuthenticationSystem:
    def __init__(self):
        self.main_window = tk.Tk()
        self.main_window.title("Home Authentication System")
        self.main_window.geometry("800x600")
        
        self.video_label = Label(self.main_window)
        self.video_label.pack()
        
        self.status_label = Label(self.main_window, text="Initializing...", font=("Arial", 16))
        self.status_label.pack()
        
        self.relay_button = Button(self.main_window, text="Open Door", command=self.activate_relay, font=("Arial", 14), bg="blue", fg="white")
        self.relay_button.pack()
        
        self.add_user_button = Button(self.main_window, text="Add User", command=self.open_add_user_window, font=("Arial", 14), bg="green", fg="white")
        self.add_user_button.pack()
        
        self.encodeListKnown = []
        self.studentIds = []
        if os.path.exists(ENCODING_FILE):
            with open(ENCODING_FILE, 'rb') as file:
                encodeListKnownWithIds = pickle.load(file)
                self.encodeListKnown, self.studentIds = encodeListKnownWithIds
        
        self.cap = cv2.VideoCapture(0)
        self.show_camera()


    def open_add_user_window(self):
        self.add_user_window = Toplevel(self.main_window)
        self.add_user_window.geometry("1150x520+320+120")
        
        self.capture_label = Label(self.add_user_window)
        self.capture_label.place(x=10, y=0, width=700, height=500)
        
        self.add_img_to_label(self.capture_label)
        
        self.entry_text_register_new_user = Entry(self.add_user_window)
        self.entry_text_register_new_user.place(x=750, y=150)
        
        self.text_label_register_new_user = Label(self.add_user_window, text='Please, \ninput Username:')
        self.text_label_register_new_user.place(x=750, y=70)
        
        self.accept_button_register_new_user_window = Button(self.add_user_window, text='Accept', bg='green', command=self.accept_register_new_user)
        self.accept_button_register_new_user_window.place(x=750, y=300)
        
    def add_img_to_label(self, label):
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = frame.copy()
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            label.imgtk = imgtk
            label.configure(image=imgtk)
    
    def accept_register_new_user(self):
        name = self.entry_text_register_new_user.get().strip()

        if not name:
            self.msg_box('Error!', 'Name cannot be empty.')
            self.add_user_window.destroy()
            return

        cv2.imwrite(os.path.join(DB_DIR, f'{name}.jpg'), self.current_frame)

        try:
            img = cv2.imread(os.path.join(DB_DIR, f"{name}.jpg"))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            encoding = face_recognition.face_encodings(img)[0]

            self.encodeListKnown.append(encoding)
            self.studentIds.append(name)

            with open(ENCODING_FILE, 'wb') as file:
                pickle.dump([self.encodeListKnown, self.studentIds], file)
            
            self.add_user_window.destroy()
            self.msg_box('Success!', f"New User '{name}' registered successfully!")
        
        except IndexError:
            self.msg_box('Error!', 'Registration failed. Please try again.')
        except Exception as e:
            self.msg_box('Error!', f"An error occurred: {str(e)}")
    
    def show_camera(self):
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        self.video_label.after(30, self.show_camera)
    
    def activate_relay(self):
        print("Relay Activated! Door Opened.")
        self.status_label.config(text="Door Opened", fg="green")
    
    def msg_box(self, title, message):
        from tkinter import messagebox
        messagebox.showinfo(title, message)
    
    def start(self):
        self.main_window.mainloop()
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app = HomeAuthenticationSystem()
    #capture_and_recognize()
    app.start()