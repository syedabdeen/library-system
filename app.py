from flask import Flask, render_template, request, redirect, flash
from data import books, members, borrow_log

app = Flask(__name__)
app.secret_key = 'library_secret_key_2024'

# HOME
@app.route('/')
def index():
    return render_template('index.html', books=books, members=members)


# ADD BOOK
@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        books.append({
            "id": request.form['id'],
            "title": request.form['title'],
            "author": request.form['author'],
            "genre": request.form['genre'],
            "available": True
        })
        flash(f'Book "{request.form["title"]}" added successfully!', 'success')
        return redirect('/')
    return render_template('add_book.html')


# ADD MEMBER
@app.route('/add_member', methods=['GET', 'POST'])
def add_member():
    if request.method == 'POST':
        members.append({
            "id": request.form['id'],
            "name": request.form['name'],
            "age": request.form['age'],
            "contact": request.form['contact'],
            "borrowed": []
        })
        flash(f'Member "{request.form["name"]}" added successfully!', 'success')
        return redirect('/')
    return render_template('add_member.html')


# BORROW BOOK (WITH DROPDOWN SUPPORT)
@app.route('/borrow', methods=['GET', 'POST'])
def borrow():
    if request.method == 'POST':
        book_id = request.form['book_id']
        member_id = request.form['member_id']

        book = next((b for b in books if b['id'] == book_id), None)
        member = next((m for m in members if m['id'] == member_id), None)

        if book and member:
            if book['available']:
                book['available'] = False
                member['borrowed'].append(book['title'])
                borrow_log.append({
                    "member": member['name'],
                    "book": book['title']
                })
                flash(f'"{book["title"]}" borrowed by {member["name"]}!', 'success')
            else:
                flash('This book is not available for borrowing.', 'error')
        else:
            flash('Invalid book or member selected.', 'error')

        return redirect('/')

    return render_template('borrow.html', books=books, members=members)


# RETURN BOOK (UPDATED)
@app.route('/return', methods=['GET', 'POST'])
def return_book():
    if request.method == 'POST':
        book_id = request.form['book_id']

        book = next((b for b in books if b['id'] == book_id), None)

        if book:
            book['available'] = True
            for m in members:
                if book['title'] in m['borrowed']:
                    m['borrowed'].remove(book['title'])
            flash(f'"{book["title"]}" returned successfully!', 'success')
        else:
            flash('Book not found.', 'error')

        return redirect('/')

    return render_template('return.html', books=books)


# REPORTS
@app.route('/reports')
def reports():
    available_books = [b for b in books if b['available']]
    borrowed_members = [m for m in members if m['borrowed']]

    genre_count = {}
    for log in borrow_log:
        for b in books:
            if b['title'] == log['book']:
                genre_count[b['genre']] = genre_count.get(b['genre'], 0) + 1

    popular_genre = max(genre_count, key=genre_count.get) if genre_count else "N/A"

    return render_template(
        'reports.html',
        available_books=available_books,
        borrowed_members=borrowed_members,
        popular_genre=popular_genre
    )


# SEARCH FUNCTION
@app.route('/search')
def search():
    query = request.args.get('query', '').lower()

    results = [
        b for b in books
        if query in b['title'].lower() or query in b['author'].lower()
    ]

    return render_template('index.html', books=results, members=members)


if __name__ == '__main__':
    app.run(debug=True)