from flask import render_template, request, redirect, flash
from flask_login import login_user, logout_user, login_required, current_user
from ccapp import app, dao, login
from datetime import date, timedelta
import math
from ccapp.models import VaiTroEnum


def khong_co_quyen_chu():
    if current_user.vaiTro != VaiTroEnum.CHU_CAN_HO:
        flash('Chỉ Chủ căn hộ mới được vào chức năng này!', 'danger')
        return True
    return False


@app.route('/')
@login_required
def index():
    if current_user.vaiTro == VaiTroEnum.CHU_CAN_HO:
        return redirect('/tong-quan')
    return redirect('/can-ho')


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

@app.route('/dang-ky')
@login_required
def dang_ky_view():
    if khong_co_quyen_chu():
        return redirect('/')
    return render_template('dang_ky.html')


@app.route('/dang-ky', methods=['POST'])
@login_required
def dang_ky_process():
    if khong_co_quyen_chu():
        return redirect('/')

    ho_ten = request.form.get('hoTen')
    username = request.form.get('username')
    password = request.form.get('password')
    xac_nhan = request.form.get('xacNhan')

    if not password or password != xac_nhan:
        flash('Mật khẩu không khớp!', 'danger')
    elif dao.check_existing_username(username):
        flash(f'{username} đã tồn tại!', 'danger')
    else:
        dao.add_nguoi_dung(ho_ten, username, password)
        flash('Đã tạo tài khoản Quản lý!', 'success')

    return redirect('/dang-ky')


@app.route('/tong-quan')
@login_required
def tong_quan_view():
    if khong_co_quyen_chu():
        return redirect('/')
    return render_template('tong_quan.html')


@app.route('/can-ho')
@login_required
def can_ho_view():
    kw = request.args.get('kw')
    tinh_trang = request.args.get('tinh_trang')
    page = int(request.args.get('page', 1))

    can_hos = dao.load_can_ho(kw=kw, tinh_trang=tinh_trang, page=page)
    pages = math.ceil(dao.count_can_ho(kw=kw, tinh_trang=tinh_trang) / app.config['PAGE_SIZE'])

    return render_template('can_ho.html', can_hos=can_hos, pages=pages, page=page)


@app.route('/hop-dong')
@login_required
def hop_dong_view():
    return render_template('hop_dong.html')


@app.route('/hoa-don')
@login_required
def hoa_don_view():
    dao.ap_dung_phi_phat_qua_han()
    hoa_dons = dao.load_hoa_don(ky=request.args.get('ky'),
                                trang_thai=request.args.get('trang_thai'))
    han_chot = date.today() - timedelta(days=15)
    return render_template('hoa_don.html', hoa_dons=hoa_dons, han_chot=han_chot,
                           hop_dongs=dao.load_hop_dong_con_hieu_luc())


@app.route('/hoa-don/lap', methods=['POST'])
@login_required
def lap_hoa_don_process():
    try:
        dao.lap_hoa_don(ma_hd=int(request.form.get('maHD')),
                        ky=request.form.get('ky'),
                        dien_moi=int(request.form.get('dienMoi')),
                        nuoc_moi=int(request.form.get('nuocMoi')),
                        phi_phat_sinh=int(request.form.get('phiPhatSinh') or 0))
        flash('Lập hóa đơn thành công!', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    return redirect('/hoa-don')


@app.route('/quy-dinh')
@login_required
def quy_dinh_view():
    if khong_co_quyen_chu():
        return redirect('/')
    return render_template('quy_dinh.html', qd=dao.load_quy_dinh())

@app.route('/quy-dinh/luu', methods=['POST'])
@login_required
def luu_quy_dinh_process():
    if khong_co_quyen_chu():
        return redirect('/')
    try:
        dao.cap_nhat_quy_dinh(dien=int(request.form.get('donGiaDien')),
                              nuoc=int(request.form.get('donGiaNuoc')),
                              dich_vu=int(request.form.get('donGiaPhiDichVu')),
                              nguoi_toi_da=int(request.form.get('soNguoiToiDa')),
                              phi_phat=int(request.form.get('mucPhiPhatQuaHan')),
                              gia_thue=int(request.form.get('giaThuePhong')))
        flash('Cập nhật quy định thành công!', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    return redirect('/quy-dinh')

@app.route('/doi-mat-khau')
@login_required
def doi_mat_khau_view():
    return render_template('doi_mat_khau.html')


@app.route('/doi-mat-khau', methods=['POST'])
@login_required
def doi_mat_khau_process():
    try:
        dao.doi_mat_khau(ma_nd=current_user.maND,
                         mk_cu=request.form.get('matKhauCu'),
                         mk_moi=request.form.get('matKhauMoi'),
                         mk_xac_nhan=request.form.get('xacNhan'))
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect('/doi-mat-khau')

    logout_user()
    flash('Đổi mật khẩu thành công! Vui lòng đăng nhập lại.', 'success')
    return redirect('/login')


@app.context_processor
def common_responses():
    return {
        'soChuaDoc': dao.count_unread_notifications(current_user.maND) if current_user.is_authenticated else 0
    }


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    app.run(debug=True)