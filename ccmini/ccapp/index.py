from flask import render_template, request, redirect, flash
from flask_login import login_user, logout_user, login_required, current_user
from ccapp import app, dao, login


@app.route('/')
def index():
    return redirect('/tong-quan')


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    user = dao.authenticate(username, password)
    if user:
        login_user(user=user)
        return redirect('/tong-quan')

    flash('Thông tin đăng nhập không hợp lệ! Vui lòng kiểm tra lại', 'danger')
    return redirect('/login')


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.route('/tong-quan')
@login_required
def tong_quan_view():
    return render_template('tong_quan.html')


@app.route('/can-ho')
@login_required
def can_ho_view():
    return render_template('can_ho.html')


@app.route('/hop-dong')
@login_required
def hop_dong_view():
    return render_template('hop_dong.html')


@app.route('/hoa-don')
@login_required
def hoa_don_view():
    return render_template('hoa_don.html')


@app.route('/quy-dinh')
@login_required
def quy_dinh_view():
    return render_template('quy_dinh.html')


@app.context_processor
def common_responses():
    return {
        'soChuaDoc': dao.count_unread_notifications(current_user.maQL) if current_user.is_authenticated else 0
    }


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    app.run(debug=True)