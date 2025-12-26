from flask import Flask, render_template, flash, request,redirect, url_for, session
import mysql.connector
import os


app = Flask(__name__)
app.secret_key = 'secret123'

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)