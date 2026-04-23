import numpy as np
import os
from flask import session
import sqlite3
import tensorflow as tf
from tensorflow import keras
from keras.models import load_model
from keras.preprocessing import image
from keras.applications.inception_v3 import preprocess_input
from flask import Flask, request,flash, render_template, redirect,url_for
from twilio.rest import Client
model = load_model("Updated-xception-diabetic-retinopathy.h5", compile=False)
app = Flask(__name__)
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            mobile TEXT,
            password TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()
app.secret_key="abc"
app.config['UPLOAD_FOLDER'] = "User_Images"
# Authenticate using an IAM API key
#client = Cloudant.iam('c2122ee4-b4d5-4cd4-a15a-26af8dc9533e-bluemix','1HTTyEGgmFvrcaEzQqHflsuHpqZ3Y4UUsChgqXcIW_Ze',connect=True)
# Create a database using an initialized client
#my_database = client.create_database('my_database')
#if my_database.exists():
    #print("Database '{0}' successfully created.".format('my_db'))
# default home page or route

user = ""

@app.route('/')
def index():
    return render_template('index.html', pred="Login", vis ="visible")

@ app.route('/index')
def home():
    return render_template("index.html", pred="Login", vis ="visible")


# registration page
@ app.route('/register',methods=["GET","POST"])
@app.route('/register', methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        mail = request.form.get("emailid")
        mobile = request.form.get("num")
        pswd = request.form.get("pass")

        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (name,email,mobile,password) VALUES (?,?,?,?)",
                      (name, mail, mobile, pswd))
            conn.commit()
            conn.close()
            return render_template("register.html", pred="Registration Successful")
        except sqlite3.IntegrityError:
            return render_template("register.html", pred="Email already exists")

    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == "POST":
        user = request.form.get('mail')
        passw = request.form.get('pass')

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (user, passw))
        data = c.fetchone()
        conn.close()

        if data:
            session['user'] = user   # optional but recommended
            return render_template('index.html',
                                   pred="Logged in as " + user,
                                   vis="hidden",
                                   vis2="visible")
        else:
            return render_template('login.html', pred="Invalid credentials")

    return render_template('login.html')

@ app.route('/logout')
def logout():
    return render_template('logout.html')

@app.route("/predict",methods=["GET", "POST"])
def predict():
    if request.method == "POST":
        f = request.files['file']
        # getting the current path 1.e where app.py is present
        basepath = os.path.dirname(__file__)
        #print ( " current path " , basepath )
        # from anywhere in the system we can give image but we want that
        filepath = os.path.join(str(basepath), 'User_Images', str(f.filename))
        #print ( " upload folder is " , filepath )
        f.save(filepath)
        img = tf.keras.utils.load_img(filepath, target_size=(299, 299))
        x = tf.keras.utils.img_to_array(img)  # ing to array
        x = np.expand_dims(x, axis=0)  # used for adding one more dimension
        #print ( x )
        img_data = preprocess_input(x)
        prediction = np.argmax(model.predict(img_data), axis=1)
        index = [' No Diabetic Retinopathy ', ' Mild NPDR ',
                 ' Moderate NPDR ', ' Severe NPDR ', ' Proliferative DR ']
        result = str(index[prediction[0]])
        print(result)
        return render_template('prediction.html', prediction=result, fname = filepath)
    else:
        return render_template("prediction.html")

@app.route('/users')
def show_users():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users")
    users = c.fetchall()
    conn.close()

    return render_template('users.html', users=users)

@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html')


@app.route('/view_users')
def view_users():
    # Example dummy data (replace with database later)
    users = [
        {"name":"Tanveer","email":"tanveer@gmail.com","mobile":"9963241653"},
        {"name":"Disanth","email":"disanth@gmail.com","mobile":"8235758648"}
    ]
    return render_template('view_users.html', users=users)

@app.route('/prediction_history')
def prediction_history():
    return render_template('prediction_history.html')

app.secret_key = "secretkey"
@app.route('/admin_login', methods=['GET','POST'])
def admin_login():
    msg = ""
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == "admin" and password == "admin123":
            session['admin'] = True
            return redirect(url_for('admin'))
        else:
            msg = "Invalid Credentials"
    
    return render_template('admin_login.html', msg=msg)

@app.route('/admin_logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))





if __name__ == "__main__":
    app.debug = False
    app.run()
