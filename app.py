from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)
def get_db_connection():
    connection = pymysql.connect(
         host="localhost",
                user= "root",
                password="",
                database="salon_barber_db",
                cursorclass=pymysql.cursors.DictCursor
    )
    return connection

@app.route('/')
def home ():
    return jsonify({"message":"Salon Post API is running!"})


@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    user_id = data.get('user_id')
    salon_id = data.get('salon_id')
    caption = data.get('caption')
    media_url = data.get('media_url')
    media_type = data.get('media_type')

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO posts (user_id, salon_id, caption, media_url, media_type) VALUES (%s,%s,%s,%s,%s)",
        (user_id, salon_id, caption, media_url, media_type)
    )
    connection.commit()
    new_id = cursor.lastrowid
    cursor.close()
    connection.close()


    return jsonify({"message":"Post created!", "post_id": new_id}), 201

@app.route('/api/posts', methods=['GET'])
def get_posts():
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM posts")
    posts = cursor.fetchall()
    cursor.close()
    connection.close()

    return jsonify(posts), 200

@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
    post = cursor.fetchone()
    cursor.close()
    connection.close()

    if post:
        return jsonify(post), 200
    else:
        return jsonify({"error":"Post not found"}), 404

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM posts WHERE id = %s", (post_id,))
    connection.commit()
    delete_rows = cursor.rowcount
    cursor.close()
    connection.close()

    if delete_rows > 0:
        return jsonify ({"message":"Post delete!"}), 200
    else:
        return jsonify({"error":"Post not found"}), 404

@app.route('/api/posts/<int:post_id>/tags', methods=['POST'])
def add_tag(post_id):
    data = request.get_json()
    salon_id = data.get('salon_id')

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO post_tags (post_id, salon_id) VALUES (%s,%s)",
        (post_id, salon_id)
    )    
    connection.commit()
    new_id = cursor.lastrowid
    cursor.close()
    connection.close()

    return jsonify({"message":"Salon tagged!", "tag_id": new_id}), 201

@app.route('/api/posts/<int:post_id>/tags', methods=['GET'])
def get_tags(post_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM post_tags WHERE post_id = %s", (post_id))
    tags = cursor.fetchall()
    cursor.close()
    connection.close()

    return jsonify(tags), 200

    


if __name__=='__main__':
    app.run(debug=True, port=5000)
