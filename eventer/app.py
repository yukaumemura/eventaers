
import os
from werkzeug.utils import secure_filename
import sys
from flask import Flask, render_template, request, redirect, url_for, flash, session, render_template_string
# PythonST配下のmodels.pyをimport
sys.path.append(os.path.join(os.path.dirname(__file__), 'PythonST'))
from models import db, Event, Venue, Reservation, User

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), 'template'))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'deta', 'eventer.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# セッション用の秘密鍵を設定
app.secret_key = 'your-very-secret-key-20240918'
db.init_app(app)

# トップページでindex.htmlを表示
@app.route('/')
def index():
    return render_template('index.html')

# 共通エラーハンドラ
@app.errorhandler(Exception)
def handle_exception(e):
    import traceback
    tb = traceback.format_exc()
    error_message = f"<h2>画面表示時に例外が発生しました</h2>"
    error_message += f"<pre>{str(e)}</pre>"
    error_message += "<h3>原因と対処方法のヒント</h3>"
    if 'Not Found' in str(e):
        error_message += "<ul><li>URLが間違っている、またはルートが未定義です。正しいURLか確認してください。</li>"
        error_message += "<li>app.pyの@app.routeデコレータで定義されているパスのみ有効です。</li>"
        error_message += "<li>サーバーが起動していない場合もこのエラーが出ます。<b>ターミナルで 'python app.py' を実行し、サーバーが起動中か確認してください。</b></li></ul>"
    elif 'file is not a database' in str(e):
        error_message += "<ul><li>データベースファイルが壊れているか、存在しません。</li>"
        error_message += "<li>\'deta/eventer.db\' を削除し、\'python app.py init-db\' で再作成してください。</li></ul>"
    else:
        error_message += "<ul><li>テンプレート名や変数名のスペルミス、DB接続エラー、未定義の変数、またはサーバーが起動していない可能性もあります。</li>"
        error_message += "<li>下記の詳細なエラー内容・トレースバックを参考に修正してください。</li>"
        error_message += "<li><b>サーバーが起動しているか、ターミナルで 'python app.py' を実行して確認してください。</b></li></ul>"
    error_message += f"<details><summary>詳細エラー情報</summary><pre>{tb}</pre></details>"
    return render_template_string(error_message), 500

# 会員登録（二段階認証）画面
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # 本来はメール送信や認証コード検証、DB登録などを行う
        flash('仮登録が完了しました（ダミー）', 'success')
        return redirect(url_for('eventer_login'))
    return render_template('register.html')

# パスワード変更画面
@app.route('/password_change', methods=['GET', 'POST'])
def password_change():
    if request.method == 'POST':
        # ここにパスワード変更処理を実装（例: バリデーションやDB更新）
        flash('パスワードを変更しました（ダミー）', 'success')
        return redirect(url_for('eventer_login'))
    return render_template('password_change.html')

@app.route('/eventer/login', methods=['GET', 'POST'])
def eventer_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            session['user_id'] = user.id
            flash('ログインしました', 'success')
            return redirect(url_for('eventer_index'))
        else:
            flash('ユーザー名またはパスワードが違います', 'danger')
    return render_template('login.html')

@app.route('/eventer/logout')
def eventer_logout():
    session.pop('user_id', None)
    flash('ログアウトしました', 'info')
    return redirect(url_for('eventer_index'))

@app.route('/eventer/reserve/<int:event_id>', methods=['GET', 'POST'])
def eventer_reserve(event_id):
    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        reservation = Reservation(event_id=event.id, user_id=1)  # 仮ユーザーID=1
        db.session.add(reservation)
        db.session.commit()
        flash('予約が完了しました', 'success')
        return redirect(url_for('eventer_reservation_history'))
    return render_template('reservation_form.html', event=event)

@app.route('/eventer/venue_list')
def eventer_venue_list():
    venues = Venue.query.order_by(Venue.name.asc()).all()
    return render_template('venue_list.html', venues=venues)

@app.route('/eventer/venue_new', methods=['GET', 'POST'])
def eventer_venue_new():
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        image_file = request.files.get('image')
        image_path = None
        if image_file and image_file.filename:
            filename = secure_filename(image_file.filename)
            upload_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            save_path = os.path.join(upload_dir, filename)
            image_file.save(save_path)
            image_path = f'uploads/{filename}'
        venue = Venue(name=name, address=address, image_path=image_path)
        db.session.add(venue)
        db.session.commit()
        flash('会場を登録しました', 'success')
        return redirect(url_for('eventer_venue_list'))
    return render_template('venue_form.html', venue=None)

@app.route('/eventer/venue_edit/<int:venue_id>', methods=['GET', 'POST'])
def eventer_venue_edit(venue_id):
    venue = Venue.query.get_or_404(venue_id)
    if request.method == 'POST':
        venue.name = request.form.get('name')
        venue.address = request.form.get('address')
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            filename = secure_filename(image_file.filename)
            upload_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            save_path = os.path.join(upload_dir, filename)
            image_file.save(save_path)
            venue.image_path = f'uploads/{filename}'
        db.session.commit()
        flash('会場を更新しました', 'success')
        return redirect(url_for('eventer_venue_list'))
    return render_template('venue_form.html', venue=venue)

@app.route('/eventer/host', methods=['GET', 'POST'])
@app.route('/eventer/host/<int:event_id>', methods=['GET', 'POST'])
def eventer_host(event_id=None):
    event = Event.query.get(event_id) if event_id else None
    venues = Venue.query.order_by(Venue.name.asc()).all()
    if request.method == 'POST':
        title = request.form.get('title')
        date = request.form.get('date')
        venue_id = request.form.get('venue_id', type=int)
        description = request.form.get('description')
        if event:
            event.title = title
            event.date = date
            event.venue_id = venue_id
            event.description = description
            flash('イベントを更新しました', 'success')
        else:
            event = Event(title=title, date=date, venue_id=venue_id, description=description)
            db.session.add(event)
            flash('イベントを作成しました', 'success')
        db.session.commit()
        return redirect(url_for('eventer_events'))
    return render_template('event_form.html', event=event, venues=venues)

@app.route('/eventer/events/<int:event_id>')
def eventer_event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template('event_detail.html', event=event)

@app.cli.command('init-db')
def init_db():
    with app.app_context():
        db.drop_all()
        db.create_all()
        print('DB initialized.')

@app.route('/eventer/events')
def eventer_events():
    events = Event.query.order_by(Event.date.asc()).all()
    return render_template('events.html', events=events)

@app.route('/eventer')
def eventer_index():
    return render_template('index.html')

@app.route('/eventer/reservation_history')
def eventer_reservation_history():
    user_id = session.get('user_id')
    if not user_id:
        flash('ログインしてください', 'warning')
        return redirect(url_for('eventer_login'))
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.reserved_at.desc()).all()
    return render_template('reservation_history.html', reservations=reservations)

@app.route('/eventer/my_events')
def eventer_my_events():
    user_id = session.get('user_id')
    if not user_id:
        flash('ログインしてください', 'warning')
        return redirect(url_for('eventer_login'))
    my_events = Event.query.filter_by(user_id=user_id).order_by(Event.date.desc()).all()
    return render_template('my_events.html', my_events=my_events)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'init-db':
        with app.app_context():
            db.create_all()
            print('DB initialized.')
    else:
        app.run(debug=True)
