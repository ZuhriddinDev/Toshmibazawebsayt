import os
import json
import shutil
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- SOZLAMALAR ---
app.secret_key = 'maxfiy_kalit_123'
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024 # 500 MB gacha fayllar (video uchun)

# --- TARJIMALAR (TRANSLATIONS) ---
TRANSLATIONS = {
    'uz': {
        'site_title': 'Toshmi baza Websayt',
        'admin_login': 'Admin Kirish',
        'search_placeholder': 'Fayllarni qidirish...',
        'search_btn': 'Qidirish',
        'back': 'Orqaga',
        'category_prefix': 'Bo\'lim:',
        'download': 'Yuklab olish',
        'no_files_in_cat': 'Bu bo\'limda fayllar yo\'q.',
        'choose_category': 'Bo\'limni tanlang:',
        'no_categories': 'Hozircha bo\'limlar mavjud emas.',
        'search_results_title': 'Qidiruv natijalari',
        'nothing_found': 'Hech narsa topilmadi.',
        'admin_panel_login_title': 'Admin Panelga Kirish',
        'password_placeholder': 'Parolni kiriting',
        'login_btn': 'Kirish',
        'back_to_home': 'Bosh sahifaga qaytish',
        'error_password': "Parol noto'g'ri!"
    },
    'ru': {
        'site_title': 'Веб-сайт базы Ташми',
        'admin_login': 'Вход админа',
        'search_placeholder': 'Поиск файлов...',
        'search_btn': 'Поиск',
        'back': 'Назад',
        'category_prefix': 'Раздел:',
        'download': 'Скачать',
        'no_files_in_cat': 'В этом разделе нет файлов.',
        'choose_category': 'Выберите раздел:',
        'no_categories': 'Разделы пока отсутствуют.',
        'search_results_title': 'Результаты поиска',
        'nothing_found': 'Ничего не найдено.',
        'admin_panel_login_title': 'Вход в админ-панель',
        'password_placeholder': 'Введите пароль',
        'login_btn': 'Войти',
        'back_to_home': 'Вернуться на главную',
        'error_password': 'Неверный пароль!'
    }
}

# Agar uploads papkasi yo'q bo'lsa, avtomatik yaratamiz
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- MA'LUMOTLARNI SAQLASH (JSON) ---
DATA_FILE = os.path.join(UPLOAD_FOLDER, 'data.json')

def load_data():
    if not os.path.exists(DATA_FILE):
        return {'announcement': '', 'files': {}, 'icons': {}, 'password': '123'}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'icons' not in data: data['icons'] = {}
            if 'password' not in data: data['password'] = '123'
            return data
    except:
        return {'announcement': '', 'files': {}, 'icons': {}, 'password': '123'}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- YORDAMCHI FUNKSIYALAR ---
def get_file_size(category, filename):
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], category, filename)
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024:
                    return f"{size:.1f} {unit}"
                size /= 1024
            return f"{size:.1f} TB"
    except:
        pass
    return "0 B"

# --- TILLARNI BOSHQARISH ---
@app.context_processor
def inject_language():
    lang = session.get('lang', 'uz')
    return dict(text=TRANSLATIONS.get(lang, TRANSLATIONS['uz']), current_lang=lang, get_file_size=get_file_size)

@app.route('/set_language/<lang>')
def set_language(lang):
    if lang in ['uz', 'ru']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

# --- SAHIFALAR ---

@app.route('/')
def index():
    data = load_data()
    
    # Qidiruv tizimi logikasi
    search_query = request.args.get('q', '').strip()
    if search_query:
        search_results = []
        categories = [d for d in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isdir(os.path.join(app.config['UPLOAD_FOLDER'], d))]
        for category in categories:
            category_path = os.path.join(app.config['UPLOAD_FOLDER'], category)
            files = [f for f in os.listdir(category_path) if os.path.isfile(os.path.join(category_path, f))]
            for file in files:
                # Fayl nomidan qidirish
                if search_query.lower() in file.lower():
                    search_results.append({'category': category, 'filename': file})
                    continue
                
                # Izohdan (description) qidirish
                key = f"{category}/{file}"
                description = data.get('files', {}).get(key, '')
                if description and search_query.lower() in description.lower():
                    search_results.append({'category': category, 'filename': file})
        
        return render_template('index.html', search_results=search_results, search_query=search_query, announcement=data.get('announcement'), descriptions=data.get('files', {}), icons=data.get('icons', {}))

    # Asosiy sahifada bo'limlarni (papkalarni) ko'rsatamiz
    categories = [d for d in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isdir(os.path.join(app.config['UPLOAD_FOLDER'], d))]
    return render_template('index.html', categories=categories, current_category=None, announcement=data.get('announcement'))

@app.route('/category/<category_name>')
def view_category(category_name):
    category_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(category_name))
    if not os.path.exists(category_path):
        return redirect(url_for('index'))
    
    data = load_data()
    files = [f for f in os.listdir(category_path) if os.path.isfile(os.path.join(category_path, f))]
    return render_template('index.html', files=files, current_category=category_name, announcement=data.get('announcement'), descriptions=data.get('files', {}), icons=data.get('icons', {}))

@app.route('/uploads/<category_name>/<filename>')
def download_file(category_name, filename):
    return send_from_directory(os.path.join(app.config['UPLOAD_FOLDER'], category_name), filename)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        data = load_data()
        if password == data.get('password', '123'):
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            lang = session.get('lang', 'uz')
            error_msg = TRANSLATIONS.get(lang, TRANSLATIONS['uz'])['error_password']
            return render_template('login.html', error=error_msg)
    return render_template('login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        action = request.form.get('action')
        
        # Yangi bo'lim yaratish
        if action == 'create_category':
            new_category = request.form.get('category_name')
            if new_category:
                category_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(new_category))
                if not os.path.exists(category_path):
                    os.makedirs(category_path)

        # Reklama/E'lonni yangilash
        elif action == 'update_announcement':
            announcement_text = request.form.get('announcement')
            data = load_data()
            data['announcement'] = announcement_text
            save_data(data)

        # Parolni o'zgartirish
        elif action == 'change_password':
            new_password = request.form.get('new_password')
            if new_password:
                data = load_data()
                data['password'] = new_password
                save_data(data)

        # Fayl yuklash
        elif action == 'upload_file':
            if 'file' not in request.files:
                return redirect(request.url)
            
            files = request.files.getlist('file')
            category = request.form.get('category')
            
            if not category or not files:
                return redirect(request.url)

            description = request.form.get('description')
            icon = request.form.get('icon')
            data = load_data()

            for file in files:
                if file.filename == '':
                    continue
                
                filename = secure_filename(file.filename)
                if not filename:
                    continue
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], category, filename))
                
                key = f"{category}/{filename}"
                
                if description:
                    data['files'][key] = description
                
                if icon:
                    data['icons'][key] = icon
            
            save_data(data)
            return redirect(url_for('admin'))

    data = load_data()
    # Admin panelda ham bo'limlar va fayllarni ko'rsatamiz
    categories = [d for d in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isdir(os.path.join(app.config['UPLOAD_FOLDER'], d))]
    files_by_category = {}
    for cat in categories:
        cat_path = os.path.join(app.config['UPLOAD_FOLDER'], cat)
        files_by_category[cat] = [f for f in os.listdir(cat_path) if os.path.isfile(os.path.join(cat_path, f))]

    return render_template('admin.html', categories=categories, files_by_category=files_by_category, announcement=data.get('announcement'), icons=data.get('icons', {}))

@app.route('/edit/<category_name>/<filename>', methods=['GET', 'POST'])
def edit_file(category_name, filename):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    category_path = os.path.join(app.config['UPLOAD_FOLDER'], category_name)
    file_path = os.path.join(category_path, filename)
    
    if not os.path.exists(file_path):
        return redirect(url_for('admin'))

    data = load_data()
    key = f"{category_name}/{filename}"
    current_description = data['files'].get(key, '')
    current_icon = data.get('icons', {}).get(key, '')

    if request.method == 'POST':
        new_filename = secure_filename(request.form.get('filename'))
        new_description = request.form.get('description')
        new_icon = request.form.get('icon')
        
        # Fayl nomini o'zgartirish
        if new_filename and new_filename != filename:
            new_file_path = os.path.join(category_path, new_filename)
            if not os.path.exists(new_file_path): # Agar bunday nomli fayl bo'lmasa
                os.rename(file_path, new_file_path)
                if key in data['files']:
                    del data['files'][key]
                if 'icons' in data and key in data['icons']:
                    del data['icons'][key]
                filename = new_filename

        # Izohni yangilash
        new_key = f"{category_name}/{filename}"
        data['files'][new_key] = new_description
        if new_icon:
            data['icons'][new_key] = new_icon
        save_data(data)
        
        return redirect(url_for('admin'))

    return render_template('edit.html', category=category_name, filename=filename, description=current_description, icon=current_icon)

@app.route('/delete/<category_name>/<filename>')
def delete_file(category_name, filename):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], category_name, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Ma'lumotlardan ham o'chiramiz
    data = load_data()
    key = f"{category_name}/{filename}"
    if key in data['files']:
        del data['files'][key]
    if 'icons' in data and key in data['icons']:
        del data['icons'][key]
        save_data(data)

    return redirect(url_for('admin'))

@app.route('/delete_category/<category_name>')
def delete_category(category_name):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    category_path = os.path.join(app.config['UPLOAD_FOLDER'], category_name)
    if os.path.exists(category_path):
        shutil.rmtree(category_path) # Papkani ichidagi hamma narsa bilan o'chirish
        
        # Ma'lumotlardan ham shu bo'limdagi fayllarni o'chiramiz
        data = load_data()
        
        # Files dan o'chirish
        keys_to_remove_files = [k for k in data['files'] if k.startswith(f"{category_name}/")]
        for k in keys_to_remove_files:
            del data['files'][k]
            
        # Icons dan o'chirish
        if 'icons' in data:
            keys_to_remove_icons = [k for k in data['icons'] if k.startswith(f"{category_name}/")]
            for k in keys_to_remove_icons:
                del data['icons'][k]
        save_data(data)

    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)