from flask import Flask, render_template, request
import json

app = Flask(__name__)

STORE_DATA = 'store.json'

@app.route('/')
def index():
     with open(STORE_DATA, 'r') as file:
         blog_posts = json.load(file)

     return render_template('index.html', posts=blog_posts)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        # We will fill this in the next step
        pass
    return render_template('add.html')


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)