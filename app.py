from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

FILE_NAME = 'entries.json'

def load_entries():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_entries(entries):
    with open(FILE_NAME, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

entries = load_entries()

@app.route('/')
def index():
    return render_template('index.html', entries=entries)

@app.route('/entry/<int:entry_id>')
def detail(entry_id):
    entry = next((e for e in entries if e['id'] == entry_id), None)
    if entry:
        return render_template('detail.html', entry=entry)
    return "Запись не найдена", 404

@app.route('/add', methods=['GET', 'POST'])
def add_entry():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if title and content:
            new_id = max([e['id'] for e in entries], default=0) + 1
            today = datetime.now().strftime('%Y-%m-%d %H:%M')
            entries.append({
                'id': new_id,
                'title': title,
                'content': content,
                'date': today
            })
            save_entries(entries)
            return redirect(url_for('index'))
            
    return render_template('add.html')

@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entry = next((e for e in entries if e['id'] == entry_id), None)
    if not entry:
        return "Запись не найдена", 404

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if title and content:
            entry['title'] = title
            entry['content'] = content
            save_entries(entries)
            return redirect(url_for('index'))
            
    return render_template('edit.html', entry=entry)

@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    global entries
    entries = [e for e in entries if e['id'] != entry_id]
    save_entries(entries)
    return redirect(url_for('index'))

@app.route('/search')
def search():
    q = request.args.get('q', '').strip().lower()
    if q:
        filtered_entries = [e for e in entries if q in e['title'].lower()]
    else:
        filtered_entries = entries
    return render_template('index.html', entries=filtered_entries, search_query=q)

@app.route('/filter/week')
def filter_week():
    week_ago = datetime.now() - timedelta(days=7)
    filtered_entries = []
    
    for e in entries:
        try:
            entry_date = datetime.strptime(e['date'][:10], '%Y-%m-%d')
            if entry_date >= week_ago:
                filtered_entries.append(e)
        except ValueError:
            continue
            
    return render_template('index.html', entries=filtered_entries)

if __name__ == '__main__':
    app.run(debug=True)