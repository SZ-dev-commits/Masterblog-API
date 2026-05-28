import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_swagger_ui import get_swaggerui_blueprint

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__, static_folder=os.path.join(base_dir, 'static'))
CORS(app)

SWAGGER_URL = "/api/docs"
API_URL = "/static/masterblog.json"

swagger_ui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': 'Masterblog API'}
)
app.register_blueprint(swagger_ui_blueprint, url_prefix=SWAGGER_URL)


POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET'])
def get_posts():
    """Return blog posts with optional sorting by title or content."""
    sort_field = request.args.get('sort')
    direction = request.args.get('direction', 'asc').lower()

    if not sort_field:
        return jsonify(POSTS)

    if sort_field not in ['title', 'content']:
        return jsonify({"error": f"Invalid sort field '{sort_field}'. Valid fields are 'title' or 'content'."}), 400

    if direction not in ['asc', 'desc']:
        return jsonify({"error": f"Invalid direction '{direction}'. Valid directions are 'asc' or 'desc'."}), 400

    reverse_order = (direction == 'desc')

    try:
        sorted_posts = sorted(POSTS, key=lambda x: x[sort_field].lower(), reverse=reverse_order)
    except AttributeError:
        sorted_posts = sorted(POSTS, key=lambda x: x[sort_field], reverse=reverse_order)

    return jsonify(sorted_posts)


@app.route('/api/posts', methods=['POST'])
def add_post():
    """Handle incoming JSON payload to create and append a new blog post."""
    request_data = request.get_json()

    if not request_data or 'title' not in request_data or 'content' not in request_data:
        return jsonify({"error": "Both 'title' and 'content' are required."}), 400

    new_id = max(post['id'] for post in POSTS) + 1 if POSTS else 1

    new_post = {
        "id": new_id,
        "title": request_data['title'],
        "content": request_data['content']
    }

    POSTS.append(new_post)

    return jsonify(new_post), 201


@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    """Remove a specific blog post by its unique integer identifier."""
    global POSTS
    post_to_delete = next((post for post in POSTS if post['id'] == post_id), None)

    if post_to_delete is None:
        return jsonify({"error": f"Post with id {post_id} not found."}), 404

    POSTS = [post for post in POSTS if post['id'] != post_id]

    return jsonify({"message": f"Post with id {post_id} has been deleted successfully."}), 200


@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    """Partially or fully update an existing blog post by its unique integer identifier."""
    post_to_update = next((post for post in POSTS if post['id'] == post_id), None)

    if post_to_update is None:
        return jsonify({"error": f"Post with id {post_id} not found."}), 404

    request_data = request.get_json() or {}

    if 'title' in request_data:
        post_to_update['title'] = request_data['title']
    if 'content' in request_data:
        post_to_update['content'] = request_data['content']

    return jsonify(post_to_update), 200


@app.route('/api/posts/search', methods=['GET'])
def search_posts():
    """Filter and return blog posts based on title or content query parameters."""
    title_query = request.args.get('title', '').lower()
    content_query = request.args.get('content', '').lower()

    filtered_posts = []

    for post in POSTS:
        match_title = title_query and title_query in post['title'].lower()
        match_content = content_query and content_query in post['content'].lower()

        if match_title or match_content:
            filtered_posts.append(post)

    return jsonify(filtered_posts), 200


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)







