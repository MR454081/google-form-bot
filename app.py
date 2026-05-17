from flask import Flask, render_template, request, redirect
from bot.google_bot import run_google_bot
from threading import Thread
import sqlite3
import random

app = Flask(__name__)

generated_otp = None


# DATABASE
def init_db():

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()


    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT,

            email TEXT,

            mobile TEXT,

            password TEXT

        )
    ''')


    # Blogs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blogs(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            title TEXT,

            content TEXT

        )
    ''')


    # Bot History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bot_history(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            form_url TEXT,

            responses TEXT

        )
    ''')

    conn.commit()

    conn.close()


# HOME
@app.route('/')
def home():
    return render_template('index.html')


# SIGNUP
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        password = request.form.get('password')

        conn = sqlite3.connect('database/users.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(name,email,mobile,password) VALUES(?,?,?,?)",
            (name, email, mobile, password)
        )

        conn.commit()
        conn.close()

        return redirect('/signin')

    return render_template('signup.html')


# SIGNIN
@app.route('/signin', methods=['GET', 'POST'])
def signin():

    if request.method == 'POST':

        login_input = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database/users.db')

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE (email=? OR mobile=?) AND password=?",
            (login_input, login_input, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return redirect('/dashboard')

        else:
            return "Invalid Credentials"

    return render_template('signin.html')


# DASHBOARD
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# BOT PAGE
@app.route('/botpage')
def botpage():
    return render_template('botpage.html')


# RUN BOT
@app.route('/runbot', methods=['POST'])
def runbot():

    form_url = request.form['form_url']
    responses = request.form['responses']

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO bot_history(form_url,responses) VALUES(?,?)",
        (form_url, responses)
    )

    conn.commit()

    conn.close()


    Thread(
        target=run_google_bot,
        args=(form_url, responses)
    ).start()


    return render_template('success.html')


# BOT HISTORY
@app.route('/history')
def history():

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bot_history")

    records = cursor.fetchall()

    conn.close()

    return render_template(
        'history.html',
        records=records
    )


# PRICING
@app.route('/pricing')
def pricing():
    return render_template('pricing.html')


# CONTACT
@app.route('/contact')
def contact():
    return render_template('contact.html')


# BLOG
@app.route('/blog')
def blog():

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM blogs")

    blogs = cursor.fetchall()

    conn.close()

    return render_template(
        'blog.html',
        blogs=blogs
    )


# DELETE BLOG
@app.route('/delete-blog/<int:id>')
def delete_blog(id):

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM blogs WHERE id=?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect('/blog')


# ADMIN LOGIN
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        if email == "mr454081@gmail.com" and password == "Mizanur94":

            return redirect('/admin-dashboard')

        else:

            return "Invalid Admin Credentials"

    return render_template('admin_login.html')


# ADMIN DASHBOARD
@app.route('/admin-dashboard')
def admin_dashboard():

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()


    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]


    cursor.execute("SELECT COUNT(*) FROM bot_history")
    total_bots = cursor.fetchone()[0]


    cursor.execute("SELECT * FROM users")
    customers = cursor.fetchall()


    conn.close()

    return render_template(
        'admin.html',
        users=total_users,
        bots=total_bots,
        customers=customers
    )


# ADMIN BLOG
@app.route('/admin-blog')
def admin_blog():
    return render_template('admin_blog.html')


# SAVE BLOG
@app.route('/save-blog', methods=['POST'])
def save_blog():

    title = request.form['title']
    content = request.form['content']

    conn = sqlite3.connect('database/users.db')

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO blogs(title,content) VALUES(?,?)",
        (title, content)
    )

    conn.commit()

    conn.close()

    return redirect('/admin-blog')


# FORGOT PASSWORD
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():

    global generated_otp

    if request.method == 'POST':

        email = request.form['email']

        if email == "mr454081@gmail.com":

            generated_otp = random.randint(100000, 999999)

            print("OTP:", generated_otp)

            return "OTP Sent (Check Terminal)"

        else:

            return "Email Not Found"

    return render_template('forgot_password.html')


# RUN
if __name__ == '__main__':

    init_db()

    app.run(debug=True)