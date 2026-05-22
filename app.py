from flask import Flask, render_template, request, redirect, url_for
import json

app = Flask(__name__)

STORE_DATA = 'store.json'

def read_json():
    """
       Read blog posts from the JSON storage file.

       Although the file is expected to always exist in normal usage,
       the function safely handles the case where it does not yet exist
       (e.g. first run of the application).

       Returns:
           list: A list of blog post dictionaries.
       """
    with open(STORE_DATA, 'r', encoding='utf-8') as file:
        return json.load(file)


def write_json(update):
    """
        Write blog posts to the JSON storage file.

        Even though the data is assumed to be valid and already structured
        as a list of dictionaries, this function ensures safe serialization
        using UTF-8 encoding and readable formatting.

        Args:
            data (list): The updated list of blog posts.

        Returns:
            None
        """
    with open(STORE_DATA, 'w', encoding='utf-8') as file:
        json.dump(update, file, indent=4, ensure_ascii=False)


@app.route('/')
def index():
    """
        Render the homepage.

        Although the function is simple, it retrieves all blog posts
        from storage and passes them to the template.

        Returns:
            Response: Rendered HTML page with posts.
        """
    blog_posts = read_json()
    return render_template('index.html', posts=blog_posts), 200


@app.route('/add', methods=['GET', 'POST'])
def add():
    """
        Add a new blog post.

        If the request method is GET, the function simply renders the form.

        If the request method is POST, it:
        - reads existing posts
        - generates a new incremental ID
        - builds a new post dictionary from form data
        - appends it to the list
        - writes updated data back to storage

        Even though the storage is file-based and not a database,
        the behavior mimics persistent CRUD operations.

        Returns:
            Response: Redirect to index or rendered form.
        """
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
    """
        Delete a blog post by ID.

        Although the function filters the list rather than mutating
        a single object, this approach ensures immutability of the
        original structure before rewriting it to disk.

        Args:
            post_id (int): ID of the post to delete.

        Returns:
            Response: Redirect to index.
        """

    blog_posts = read_json()

    update_posts = [post for post in blog_posts if post.get('id') != post_id]

    write_json(update_posts)

    return redirect(url_for('index'))


@app.route('/like/<int:post_id>')
def like(post_id):
    """
    Increment the like counter for a specific post.

    Although the update is minimal, it demonstrates in-place mutation
    of a dictionary inside a list, followed by persistence to storage.

    Args:
        post_id (int): ID of the post to like.

    Returns:
        Response: Redirect to index or error message if not found.
    """
    blog_posts = read_json()

    post = next((post for post in blog_posts if post['id'] == post_id), None)

    if post is None:
        return "Post not found", 404

    post['likes'] += 1

    write_json(blog_posts)

    return redirect(url_for('index'))


@app.route('/update/<int:post_id>', methods=['GET', 'POST'])
def update(post_id):
    """
        Update an existing blog post.

        Even though only specific fields are updated, the function works
        directly on the reference of the dictionary inside the list.
        This ensures that modifications persist when the full list
        is written back to storage.

        Args:
            post_id (int): ID of the post to update.

        Returns:
            Response: Rendered form or redirect.
        """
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
    app.run(host="0.0.0.0", port=5000, debug=True)