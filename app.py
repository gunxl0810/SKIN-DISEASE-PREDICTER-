from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
import numpy as np
from tensorflow.keras.models import load_model
from tkinter import messagebox
import mysql.connector
from datetime import datetime

root = Tk()

root.title("SkinLens AI")
root.state("zoomed")
root.configure(bg="#FAFAFA")
selected_image_path = ""
model = load_model("skin_disease_model.h5")
preview_label = None
result_preview_model = None

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()


# ===== FUNCTION =====

def show_frame(frame):
    frame.tkraise()

def select_image():
    global selected_image_path
    file_path = filedialog.askopenfilename(
        title="Select Skin Image",
        filetypes=[
            ("Image Files", "*.jpg *.jpeg *.png")
        ]
    )

    if file_path:
        selected_image_path = file_path
        print("Selected Image:",selected_image_path)

    image = Image.open(selected_image_path)
    image = image.resize((250, 250))
    photo = ImageTk.PhotoImage(image)
    preview_label.config(image=photo)
    preview_label.image = photo

class_names = [
    "Actinic Keratoses (AKIEC)",
    "Basal Cell Carcinoma (BCC)",
    "Benign Keratosis (BKL)",
    "Dermatofibroma (DF)",
    "Melanoma (MEL)",
    "Melanocytic Nevus (NV)",
    "Vascular Lesion (VASC)"
]

def analyse_image():

    global selected_image_path

    if selected_image_path == "":
        print("No image selected")
        return

    image = Image.open(selected_image_path)
    image = image.resize((128, 128))
    image = np.array(image)
    image = image / 255.0
    image = np.expand_dims(image, axis=0)
    prediction = model.predict(image)
    confidence = np.max(prediction) * 100
    predicted_class = class_names[np.argmax(prediction)]

    result_disease.set(f"Disease: {predicted_class}")

    result_confidence.set(
        f"Confidence: {confidence:.2f}%"
    )

    # AI Instructions
    if confidence >= 50:

        result_instruction.set(
            "AI prediction confidence is strong. Please consult a dermatologist for professional medical confirmation."
        )
    elif confidence >= 30:

        result_instruction.set(
            "Moderate confidence detected. Try using a clearer skin image for better AI analysis."
        )
    else:

        result_instruction.set(
            "Low confidence prediction. The image may be unclear or the condition may visually overlap with other diseases."
        )

    result_img = Image.open(selected_image_path)
    result_img = result_img.resize((250,250))
    result_photo = ImageTk.PhotoImage(result_img)
    result_image_label.config(image = result_photo)
    result_image_label.image= result_photo
    result_image_label.pack(pady=20)
    show_frame(result_page)

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="ai_skin_analyser"

    )
       
def create_account():
    first_name = first_name_entry.get()
    last_name = last_name_entry.get()
    mobile = mobile_entry.get()
    email = email_entry.get()
    password = password_entry.get()
    confirm_password = confirm_password_entry.get()

    if first_name == "":
        messagebox.showerror("Error","First name required")
        return
    if last_name == "":
        messagebox.showerror("Error","Last name required")
        return
    if mobile == "":
        messagebox.showerror("Error","mobile number required")
        return
    if email == "":
        messagebox.showerror("Error","email account required")
        return
    if password != confirm_password:
        messagebox.showerror("Error","Password do not match")
        return   

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""SELECT * FROM users WHERE email=%s OR mobile=%s """ ,(email,mobile))
    existing_user1 = cursor.fetchone()

    cursor.execute("""SELECT * FROM users WHERE first_name =%s OR last_name=%s """,(first_name,last_name))
    existing_user2 = cursor.fetchone()

    if existing_user1:

        messagebox.showerror("Error","Email or mobile number already exist")
        cursor.close()
        conn.close()
        return

    if existing_user2:

        messagebox.showerror("Error","Username already exist")
        cursor.close()
        conn.close()
        return
 
    conn = connect_db()
    cursor = conn.cursor()

    query = """ INSERT INTO users
          (first_name, last_name, mobile, email, password)
          VALUES (%s, %s, %s, %s, %s)"""
    
    values =(first_name, last_name, mobile, email, password)

    cursor.execute(query, values)

    conn.commit()
    cursor.close()
    conn.close()
    
    messagebox.showinfo("Success","Account created successfully")

    show_frame(dashboard_page)
    
def login_user():
    email_or_mobile= login_email_entry.get()
    password= login_password_entry.get()
    conn = connect_db()
    cursor = conn.cursor()

    query = """ SELECT * FROM users WHERE (email= %s OR mobile =%s) AND password= %s """

    cursor.execute(
        query,
        (
            email_or_mobile,
            email_or_mobile,
            password
        )
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        messagebox.showinfo(
            "Success",
            "Login Successful"
        )

        show_frame(dashboard_page)

    else:
        messagebox.showerror(
            "Error",
            "Invalid Credentials"
        )

# ===== CONTAINER =====
container = Frame(root)
container.pack(fill="both", expand=True)

# ===== PAGES =====

front_page = Frame(container, bg="#FAFAFA")
auth_page = Frame(container, bg="#FAFAFA")
signup_page = Frame(container, bg="#FAFAFA")
login_page = Frame(container, bg="#FAFAFA")
dashboard_page = Frame(container, bg="#FAFAFA")
result_page = Frame(container, bg="#FAFAFA")

for frame in (front_page, auth_page, signup_page, login_page, dashboard_page, result_page):
    frame.place(relwidth=1, relheight=1)

# ===== FRONT PAGE =====

header = Frame(
    front_page,
    bg="white",
    height=80
)

header.pack(fill=X)

header.pack_propagate(False)

Label(
    header,
    text="🎓",
    font=("Segoe UI",28),
    bg="white"
).pack(side=LEFT,padx=40)

Label(
    header,
    text="SkinLens AI",
    font=("Segoe UI",18,"bold"),
    fg="#1D1D1F",
    bg="white"
).pack(side=LEFT)

content= Frame(front_page,bg="#FAFAFA")

content.pack(fill=BOTH, expand= True)

Label (content,text="AI Skin Disease \nClassifier.",
               font=("Segoe UI",48,"bold"),fg="#1D1D1F",
               bg="#FAFAFA",justify= CENTER).pack(pady=45)

Label (content,text="AI powered skin disease prediction & analysis",
               font=("Segoe UI" ,14), fg="#6E6E73",
               bg="#FAFAFA").pack(pady=10)

Button(content,text="Get Started",font=("Segoe UI",12), fg="white",
       bg="#0074FF", relief=FLAT, padx=45, pady=15,cursor="hand2",bd=0,
       command=lambda: show_frame(auth_page)).pack(pady=40)
              
# ===== AUTH PAGE =====

header = Frame(auth_page, bg="white", height=80)
header.pack(fill=X)

header.pack_propagate(False)

auth_content = Frame(auth_page, bg="#FAFAFA")
auth_content.pack(pady=80)

Label(
    header,
    text="🎓",
    font=("Segoe UI",28),
    bg="white"
).pack(side=LEFT,padx=40)

Label(header,
      text="SkinLens AI",
      font=("Segoe UI", 18, "bold"),
      bg="white",
      fg="#1D1D1F").pack(side=LEFT)

Label(auth_content,
      text="Welcome!",
      font=("Segoe UI",42,"bold"),
      fg="#1D1D1F",
      bg="#FAFAFA").pack(pady=(0,10))

Label(auth_content,
      text="To continue your AI skin analysis you need to Login",
      font=("Segoe UI",13),
      fg="#6E6E73",
      bg="#FAFAFA").pack()

auth_btn_frame = Frame(auth_content,bg="#FAFAFA")
auth_btn_frame.pack(pady=50)


# Sign In button
Button(
    auth_btn_frame,
    text="Sign up",
    font=("Segoe UI",12),
    bg="#007AFF",
    fg="white",
    relief=FLAT,
    width=12,
    padx=20,
    pady=12,
    bd=0,
    command=lambda: show_frame(signup_page)
).pack(side= LEFT,padx=10)


# Login button
Button(
    auth_btn_frame,
    text="Login",
    font=("Segoe UI",12),
    bg="white",
    fg="#007AFF",
    relief=SOLID,
    width=12,
    bd=1,
    padx=20,
    pady=12,
    command=lambda: show_frame(login_page)
).pack(side= LEFT,padx=10)


# Back button
Button(auth_page,
       text="← Back",
       font=("Segoe UI", 11),
       bg="#FAFAFA",
       bd=0,
       cursor="hand2",
       command=lambda: show_frame(front_page)
).place(x=1150, y=650)

# ================= SIGNUP PAGE =================

# Header
header = Frame(signup_page, bg="white", height=80)
header.pack(fill=X)

header.pack_propagate(False)

Label(
    header,
    text="🎓",
    font=("Segoe UI",28),
    bg="white"
).pack(side=LEFT,padx=40)

Label(header,
      text="SkinLens AI",
      font=("Segoe UI", 18, "bold"),
      bg="white",
      fg="#1D1D1F").pack(side=LEFT)

Button(signup_page,
       text="← Back",
       font=("Segoe UI", 11),
       bg="#FAFAFA",
       bd=0,
       cursor="hand2",
       command=lambda: show_frame(auth_page)
).place(x=1150, y=650)

Label(signup_page,
      text="Register for Personalysed Analysis",
      font=("Segoe UI", 28, "bold"),
      fg="#1D1D1F",
      bg="#FAFAFA").pack(pady=(30,10))

Label(signup_page,
      text="Join SkinLens AI today & analyse",
      font=("Segoe UI", 13),
      fg="#6E6E73",
      bg="#FAFAFA").pack()

# Form Frame
form_frame = Frame(signup_page, bg="#FAFAFA")
form_frame.pack(pady=25)

name_frame = Frame(form_frame, bg="#FAFAFA")
name_frame.pack(pady=10)

#First Name
first_name_frame = Frame(name_frame, bg="#FAFAFA")
first_name_frame.pack(side=LEFT, padx=8)

Label(first_name_frame,
      text="First Name",
      font=("Segoe UI",10),
      fg="#6E6E73",
      bg="#FAFAFA").pack(anchor="w")

first_name_entry = Entry(
      first_name_frame,
      font=("Segoe UI",12),
      relief=FLAT,
      bg="#F2F2F7",
      width=16)

first_name_entry.pack(ipady=4)

#Last Name
last_name_frame = Frame(name_frame, bg="#FAFAFA")
last_name_frame.pack(side=LEFT, padx=8)

Label(last_name_frame,
      text="Last Name",
      font=("Segoe UI",10),
      fg="#6E6E73",
      bg="#FAFAFA").pack(anchor="w")

last_name_entry = Entry(
      last_name_frame,
      font=("Segoe UI",12),
      relief=FLAT,
      bg="#F2F2F7",
      width=16)

last_name_entry.pack(ipady=4)

# Mobile
Label(form_frame,
      text="Mobile Number",
      font=("Segoe UI",10),
      fg="#6E6E73",
      bg="#FAFAFA").pack(anchor="w")

mobile_entry = Entry(form_frame,
      font=("Segoe UI", 12),relief=FLAT,bg="#F2F2F7",
      width=34)

mobile_entry.pack(pady=10,ipady=4)

# Email
Label(form_frame,
      text="Your Email",
      font=("Segoe UI",10),
      fg="#6E6E73",bg="#FAFAFA").pack(anchor="w")

email_entry = Entry(
    form_frame,
    font=("Segoe UI",12),
    relief=FLAT,
    bg="#F2F2F7",
    width=34
)

email_entry.pack(pady=10, ipady=4)

# Password
password_frame = Frame(form_frame,bg="#FAFAFA")
password_frame.pack(pady=10)

pswd_frame = Frame(password_frame,bg="#FAFAFA")
pswd_frame.pack(side= LEFT,padx=8)

Label(pswd_frame,text="Set Password",font=("Segoe UI",10),
      fg="#6E6E73", bg="#FAFAFA").pack(anchor="w")

password_entry = Entry(pswd_frame,
      font=("Segoe UI", 12),relief=FLAT,bg="#F2F2F7",
      width=16,
      show="*")

password_entry.pack(pady=10, ipady=4)

# Confirm Password
pswd_frame2= Frame(password_frame,bg="#FAFAFA")
pswd_frame2.pack(side= LEFT,padx=8)

Label(pswd_frame2,text="Confirm Password",font=("Segoe UI",10),
      fg="#6E6E73", bg="#FAFAFA").pack(anchor="w")

confirm_password_entry = Entry(pswd_frame2,
      font=("Segoe UI", 12),relief=FLAT,bg="#F2F2F7",
      width=16,
      show="*")

confirm_password_entry.pack(pady=10, ipady=4)

# Submit Button
Button(signup_page,
       text="Create Account",
       font=("Segoe UI", 12),
       bg="#007AFF",
       fg="white",
       relief=FLAT,
       padx=40,
       pady=12,
       cursor="hand2",
       bd=0, command= create_account).pack(pady=20)

# ================= LOGIN PAGE =================

# Header
header = Frame(login_page, bg="white", height=80)
header.pack(fill=X)

header.pack_propagate(False)

Label(header,
      text="🎓",
      font=("Segoe UI ", 28),
      bg="white").pack(side=LEFT, padx=40)

Label(header,
      text="SkinLens AI",
      font=("Segoe UI", 18, "bold"),
      bg="white",
      fg="#1D1D1F").pack(side=LEFT)

Label(login_page,
      text="Access your insights",
      font=("Segoe UI",34,"bold"),
      fg="#1D1D1F",
      bg="#FAFAFA").pack(pady=(80,10))

Label(login_page,
      text="Login to continue your AI skin analysis",
      font=("Segoe UI",13),
      fg="#6E6E73",
      bg="#FAFAFA").pack()

form_frame = Frame(login_page, bg="#FAFAFA")
form_frame.pack(pady=30)

# Back
Button(login_page,
       text="← Back",
       font=("Segoe UI", 11),
       bg="#FAFAFA",
       bd=0,
       cursor="hand2",
       command=lambda: show_frame(auth_page)
).place(x=1150, y=650)

# Email / Mobile
Label(form_frame,
      text="Email",
      font=("Segoe UI",10),
      fg="#6E6E73",
      bg="#FAFAFA").pack(anchor="w")

login_email_entry= Entry(form_frame,
      font=("Segoe UI", 12),relief=FLAT,bg="#F2F2F7",
      width=35)
login_email_entry.pack(pady=10,ipady=4)

# Password
Label(form_frame,text="Password",
      font=("Segoe UI",10),
      fg="#6E6E73",
      bg="#FAFAFA").pack(anchor="w")

login_password_entry= Entry(form_frame,
      font=("Segoe UI", 12),relief=FLAT,bg="#F2F2F7",
      width=35,show="*")
login_password_entry.pack(pady=10,ipady=4)

# Login Button
Button(form_frame,
       text="Sign in",
       font=("Segoe UI", 12),
       bg="#007AFF",
       fg="white",
       relief=FLAT,
       padx=40,
       pady=12,
       cursor="hand2",
       bd=0, command= login_user
).pack(pady=20)


# ================= DASHBOARD PAGE =================

# --- Background fix ---
dashboard_page.configure(bg="#FAFAFA")

# --- Header (unchanged) ---
header = Frame(dashboard_page, bg="white", height=80)
header.pack(fill=X)
header.pack_propagate(False)

Label(header,
      text="🎓",
      font=("Segoe UI", 28),
      bg="white").pack(side=LEFT, padx=40)

Label(header,
      text="SkinLens AI",
      font=("Segoe UI", 18, "bold"),
      bg="white",
      fg="#1D1D1F").pack(side=LEFT)

result_disease = StringVar()
result_confidence = StringVar()
result_instruction = StringVar()
result_datetime = StringVar()

Label(dashboard_page,
      text="Welcome to SkinLens AI",
      font=("Segoe UI", 34, "bold"),
      fg="#1D1D1F",
      bg="#FAFAFA").pack(pady=(60, 8))

Label(dashboard_page,
      text="Upload a skin image for AI analysis",
      font=("Segoe UI", 14),
      fg="#6E6E73",
      bg="#FAFAFA").pack()

button_frame = Frame(dashboard_page, bg="#FAFAFA")
button_frame.pack(pady=30)

Button(button_frame,
       text="Select Photo",
       font=("Segoe UI", 12),
       bg="white",
       fg="#007AFF",
       relief=SOLID,
       bd=1,
       padx=35,
       pady=12,
       cursor="hand2",
       command=select_image
).pack(side=LEFT, padx=10)

Button(button_frame,
       text="Analyse",
       font=("Segoe UI", 12),
       bg="#007AFF",
       fg="white",
       relief=FLAT,
       bd=0,
       padx=55,
       pady=12,
       cursor="hand2",
       command=analyse_image
).pack(side=LEFT, padx=10)

# --- Image Preview ---
preview_label = Label(dashboard_page, bg="#FAFAFA")
preview_label.pack(pady=20)

# --- Back Button ---
Button(dashboard_page,
       text="← Back",
       font=("Segoe UI", 11),
       bg="#FAFAFA",
       bd=0,
       cursor="hand2",
       command=lambda: show_frame(front_page)
).place(x=1150, y=650)

# ================= RESULT PAGE =================

header = Frame(result_page, bg="white", height=80)
header.pack(fill=X)

header.pack_propagate(False)

Label(header,
      text="🎓",
      font=("Segoe UI ", 28),
      bg="white").pack(side=LEFT, padx=40)

Label(header,
      text="SkinLens AI",
      font=("Segoe UI", 18, "bold"),
      bg="white",
      fg="#1D1D1F").pack(side=LEFT)

Button(result_page,
       text="← Back",
       font=("Segoe UI", 11),
       bg="#FAFAFA",
       bd=0,
       cursor="hand2",
       command=lambda: show_frame(dashboard_page)
).place(x=1150, y=650)

Label(result_page,
      text="AI Analysis Result",
      font=("Segoe UI", 34, "bold"),
      fg="#1D1D1F",
      bg="#FAFAFA").pack(pady=50)

# Result Card
result_card = Frame(
    result_page,
    bg="white",
    bd=1
)

result_card.pack(
    pady=20,
    ipadx=40,
    ipady=20
)
result_image_label = Label(result_page,bg="#FAFAFA")
result_image_label.pack(pady= 10)

result_card.pack(pady=40,
                 ipadx=40,
                 ipady=120)

# Disease Name
Label(result_card,
      textvariable=result_disease,
      font=("Segoe UI", 24, "bold"),
      fg="#007AFF",
      bg="white").pack(pady=15)

Label(
    result_card,
    text="TEST CONFIDENCE",
    font=("Segoe UI",18),
    fg="red",
    bg="white"
).pack(pady=10)

Label(
    result_card,
    textvariable=result_confidence,
    font=("Segoe UI", 16, "bold"),
    fg="green",
    bg="white"
).pack(pady=8)

Label(
    result_card,
    textvariable=result_datetime,
    font=("Segoe UI", 12),
    fg="#666666",
    bg="white"
).pack(pady=5)

Label(
    result_card,
    text="AI Recommendation",
    font=("Segoe UI", 14),
    bg="white"
).pack(pady=(20,5))

Label(
    result_card,
    textvariable=result_instruction,
    font=("Segoe UI", 11),
    bg="white",
    wraplength=500,
    justify=CENTER
).pack()

# ===== START PAGE =====

show_frame(front_page)

root.mainloop()
