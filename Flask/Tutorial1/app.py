from flask import Flask

app = Flask(__name__)

@app.route('/')
def welcome():
    return "Welcome to Flask. This is an amazing tutorial."

if __name__ == '__main__':
    app.run(debug=True)