from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'super-secret-key-change-this'  # Замените на случайную строку

# Хранилище заявок (в памяти)
# В реальном проекте лучше использовать базу данных (SQLite, PostgreSQL)
submissions = []

# Главная страница
@app.route('/')
def index():
    return render_template('index.html')

# Админ-панель (отображаем всегда, вход через JS внутри admin.html)
@app.route('/admin')
def admin_panel():
    return render_template('admin.html')

# API для входа (используется JavaScript из admin.html)
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    password = data.get('password')
    
    # Пароль для входа
    if password == 'admin123':
        session['logged_in'] = True
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Неверный пароль'}), 401

# Выход из админки
@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.pop('logged_in', None)
    return jsonify({'success': True})

# Проверка сессии
@app.route('/api/check-auth')
def check_auth():
    return jsonify({'logged_in': session.get('logged_in', False)})

# Обработка формы обратной связи (с главной страницы)
@app.route('/submit-form', methods=['POST'])
def submit_form():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        message = request.form.get('message')
        
        if not name or not phone or not message:
            return jsonify({'success': False, 'message': 'Все поля обязательны'}), 400
        
        # Сохраняем заявку
        new_submission = {
            'id': len(submissions) + 1,
            'name': name,
            'phone': phone,
            'message': message,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'status': 'new'  # new или read
        }
        submissions.append(new_submission)
        
        print(f"Новая заявка сохранена: {name}, {phone}")
        return jsonify({'success': True, 'message': 'Спасибо! Ваше сообщение отправлено.'})

# API для получения заявок (для админки)
@app.route('/api/requests')
def get_requests():
    if not session.get('logged_in'):
        return jsonify([]), 403
    return jsonify(submissions)

# API для обновления статуса заявки
@app.route('/api/update-status', methods=['POST'])
def update_status():
    if not session.get('logged_in'):
        return jsonify({'success': False}), 403
        
    data = request.json
    req_id = data.get('id')
    status = data.get('status')
    
    for req in submissions:
        if req['id'] == req_id:
            req['status'] = status
            return jsonify({'success': True})
            
    return jsonify({'success': False}), 404

# API для удаления заявки
@app.route('/api/delete-request', methods=['POST'])
def delete_request():
    if not session.get('logged_in'):
        return jsonify({'success': False}), 403
        
    data = request.json
    req_id = data.get('id')
    
    global submissions
    submissions = [req for req in submissions if req['id'] != req_id]
    
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)