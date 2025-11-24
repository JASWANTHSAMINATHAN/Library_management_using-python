from flask import Flask,jsonify,request
import mysql.connector

app=Flask(__name__)
#DB CONNECTION
db=mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345",
    database="librarydb"
)
cursor=db.cursor(dictionary=True)
cursor.execute("CREATE TABLE IF NOT EXISTS books(id INT AUTO_INCREMENT PRIMARY KEY,title VARCHAR(255) UNIQUE,author VARCHAR(255),year INT)")
db.commit()
#GET ALL BOOKS
@app.get("/books")
def get_all_books():
    cursor.execute("SELECT * FROM books")
    books=cursor.fetchall()
    return jsonify(books),200
#GET BOOK BY ID
@app.get("/books/<int:id>")
def get_book_by_id(id):
    cursor.execute("SELECT * FROM books WHERE id=%s",(id,))
    book=cursor.fetchone()
    if not book:
        return jsonify({"error": "Book not found"}),404  
    return jsonify(book),200
#GET BOOK BY TITLE
@app.get("/books/title/<string:title>")
def get_book_by_title(title):
    cursor.execute("SELECT * FROM books WHERE title=%s",(title,))
    book=cursor.fetchone()
    if not book:
        return jsonify({"error": "Book not found"}),404
    return jsonify(book),200
#SEARCH BOOKS BY TITLE
@app.get("/books/search")
def search_books():
    title=request.args.get("title")
    if not title:
        return jsonify({"error":"Search query cannot be empty"}),400
    cursor.execute("SELECT * FROM books WHERE title LIKE %s",('%'+title+'%',))
    books=cursor.fetchall()
    if not books:
        return jsonify({"message":"No books found"}),404
    return jsonify(books),200
#ADD NEW BOOK
@app.post("/books")
def add_book():
    data=request.get_json()
    required=("title","author","year")
    if not all(key in data for key in required):
        return jsonify({"error":"Missing fields:title,author,year are required"}),400
    cursor.execute("SELECT * FROM books WHERE title=%s",(data["title"],))
    existing=cursor.fetchone()
    if existing:
        return jsonify({"error":"A book with this title already exists"}),409
    cursor.execute("INSERT INTO books (title,author,year) VALUES(%s, %s, %s)",(data["title"],data["author"],data["year"]))
    db.commit()
    return jsonify({"message":"Book added successfully"}),201
#UPDATE BOOK
@app.put("/books/<int:id>")
def update_book(id):
    data=request.get_json()
    required=("title","author","year")
    if not all(key in data for key in required):
        return jsonify({"error":"Missing fields:title,author,year are required"}),400
    cursor.execute("SELECT * FROM books WHERE id=%s",(id,))
    old_book=cursor.fetchone()
    if not old_book:
        return jsonify({"error":"Book not found"}),404
    cursor.execute("SELECT * FROM books WHERE title=%s AND id!=%s",(data["title"],id))
    conflict=cursor.fetchone()
    if conflict:
        return jsonify({"error":"Another book with this title already exists"}),409
    cursor.execute(
        "UPDATE books SET title=%s, author=%s, year=%s WHERE id=%s",
        (data["title"],data["author"],data["year"],id)
    )
    db.commit()
    return jsonify({"message":"Book updated successfully"}),200
#PARTIALLY UPDATE BOOK BY PATCH METHOD
@app.patch("/books/<int:id>")
def patch_book(id):
    data=request.get_json()
    cursor.execute("SELECT * FROM books WHERE id=%s",(id,))
    book=cursor.fetchone()
    if not book:
        return jsonify({"error":"Book not found"}),404
    update_fields=[]
    values=[]
    if "title" in data:
        cursor.execute("SELECT * FROM books WHERE title=%s AND id!=%s",(data["title"],id))
        conflict=cursor.fetchone()
        if conflict:
            return jsonify({"error":"Another book with this title already exists"}),409   
        update_fields.append("title=%s")
        values.append(data["title"])
    if "author" in data:
        update_fields.append("author=%s")
        values.append(data["author"])
    if "year" in data:
        update_fields.append("year=%s")
        values.append(data["year"])
    if not update_fields:
        return jsonify({"error":"No valid fields to update"}),400
    query="UPDATE books SET "+", ".join(update_fields)+" WHERE id=%s"
    values.append(id)
    cursor.execute(query,tuple(values))
    db.commit()
    return jsonify({"message":"Book partially updated successfully"}),200
#DELETE BOOK BY DELETE METHOD
@app.delete("/books/<int:id>")
def delete_book(id):
    cursor.execute("SELECT * FROM books WHERE id=%s",(id,))
    book=cursor.fetchone()
    if not book:
        return jsonify({"error":"Book not found"}),404
    cursor.execute("DELETE FROM books WHERE id=%s",(id,))
    db.commit()
    return jsonify({"message":"Book deleted successfully"}),200
if __name__=="__main__":
    app.run(debug=True)
