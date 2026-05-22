from flask import Flask, render_template, request, redirect, url_for
import json

app = Flask(__name__)

STORE_DATA = 'store.json'

def read_json():
    with open(STORE_DATA, 'r') as file:
        return json.load(file)

def write_json(update):
    with open(STORE_DATA, 'w') as file:
        json.dump(update, file, indent=4)


@app.route('/')
def index():
    blog_posts = read_json()
    return render_template('index.html', posts=blog_posts), 200

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        blog_posts = read_json()

        new_id = max([post['id'] for post in blog_posts], default=0) + 1

        new_post = {
            'id': new_id,
            'author': request.form.get('author'),
            'title': request.form.get('title'),
            'content': request.form.get('content'),
            'likes': 0
        }

        blog_posts.append(new_post)
        write_json(blog_posts)

        return redirect(url_for('index'))

    return render_template('add.html')

@app.route('/delete/<int:post_id>')
def delete(post_id):
    blog_posts = read_json()

    update_posts = [post for post in blog_posts if post.get('id') != post_id]

    write_json(update_posts)

    return redirect(url_for('index'))

@app.route('/like/<int:post_id>')
def like(post_id):

    blog_posts = read_json()

    post = next((post for post in blog_posts if post['id'] == post_id), None)

    if post is None:
        return "Post not found", 404

    post['likes'] += 1

    write_json(blog_posts)

    return redirect(url_for('index'))

@app.route('/update/<int:post_id>', methods=['GET', 'POST'])
def update(post_id):
    blog_posts = read_json()
    post = next((post for post in blog_posts if post.get('id') == post_id), None)

    if post is None:
        return "Post not found", 404

    if request.method == 'POST':
        post['author'] = request.form.get('author')
        post['title'] = request.form.get('title')
        post['content'] = request.form.get('content')

        write_json(blog_posts)
        return redirect(url_for('index'))

    return render_template('update.html', post=post)



if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)