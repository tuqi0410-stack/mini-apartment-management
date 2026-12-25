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
        return redirect('/')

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

    tu_thang = request.args.get('tu_thang')
    tu_nam = request.args.get('tu_nam')
    den_thang = request.args.get('den_thang')
    den_nam = request.args.get('den_nam')
    dang_loc = any([tu_thang, tu_nam, den_thang, den_nam])
    page = max(1, int(request.args.get('page', 1)))
    so_hd_moi_trang = 3

    try:
        if dang_loc and not (tu_thang and tu_nam and den_thang and den_nam):
            raise ValueError('Vui lòng chọn đầy đủ tháng và năm!')

        tu_ky = f"{int(tu_nam):04d}-{int(tu_thang):02d}" if dang_loc else None
        den_ky = f"{int(den_nam):04d}-{int(den_thang):02d}" if dang_loc else None
        tk_doanh_thu = dao.thong_ke_doanh_thu(tu_thang=tu_ky, den_thang=den_ky)
    except ValueError as e:
        msg = str(e)
        if 'invalid literal' in msg:
            msg = 'Tháng hoặc năm không hợp lệ!'
        flash(msg, 'danger')
        tk_doanh_thu = dao.thong_ke_doanh_thu()
        dang_loc = False

    hop_dongs = dao.lay_hop_dong_sap_het_han(so_ngay=30, page=page, page_size=so_hd_moi_trang)
    pages = math.ceil(dao.dem_hop_dong_sap_het_han(so_ngay=30) / so_hd_moi_trang)

    return render_template('tong_quan.html',
                           tk_phong=dao.thong_ke_tinh_trang_phong(),
                           doanh_thu_thang=dao.doanh_thu_thang_hien_tai(),
                           tk_doanh_thu=tk_doanh_thu,
                           dang_loc=dang_loc,
                           hop_dongs_sap_het_han=hop_dongs,
                           page=page,
                           pages=pages,
                           hom_nay=date.today())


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
    hop_dongs = dao.load_hop_dong(trang_thai=request.args.get('trang_thai'))
    return render_template('hop_dong.html',
                           hop_dongs=hop_dongs,
                           can_ho_trong=dao.load_can_ho_trong(),
                           qd=dao.load_quy_dinh())


@app.route('/hop-dong/lap', methods=['POST'])
@login_required
def lap_hop_dong_process():
    try:
        dao.lap_hop_dong(ma_can=request.form.get('maCan'),
                         ho_ten=request.form.get('hoTen'),
                         cccd=request.form.get('cccd'),
                         sdt=request.form.get('sdt'),
                         so_nguoi_o=int(request.form.get('soNguoiO')),
                         ngay_bat_dau=request.form.get('ngayBatDau'),
                         thoi_han_thang=int(request.form.get('thoiHanThang')),
                         tien_coc=int(request.form.get('tienCoc')))
        flash('Lập hợp đồng thành công!', 'success')
    except (ValueError, TypeError) as e:
        flash(str(e), 'danger')
    return redirect('/hop-dong')

@app.route('/hop-dong/<int:ma_hd>/thanh-ly', methods=['POST'])
@login_required
def thanh_ly_hop_dong_process(ma_hd):
    try:
        dao.thanh_ly_hop_dong(ma_hd)
        flash('Thanh lý hợp đồng thành công! Căn hộ đã chuyển về trạng thái Trống.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    return redirect('/hop-dong')

@app.route('/hoa-don')
@login_required
def hoa_don_view():
    dao.ap_dung_phi_phat_qua_han()
    thang = request.args.get('thang')
    nam = request.args.get('nam')
    ky = f"{int(nam):04d}-{int(thang):02d}" if thang and nam else None
    hoa_dons = dao.load_hoa_don(ky=ky,
                                trang_thai=request.args.get('trang_thai'))
    han_chot = date.today() - timedelta(days=15)
    return render_template('hoa_don.html', hoa_dons=hoa_dons, han_chot=han_chot,
                           hop_dongs=dao.load_hop_dong_con_hieu_luc(),
                           tao_url_qr=dao.tao_url_qr,
                           so_tien_can_thu=dao.so_tien_can_thu,
                           hom_nay=date.today())

@app.route('/hoa-don/lap', methods=['POST'])
@login_required
def lap_hoa_don_process():
    try:
        thang = int(request.form.get('thang'))
        nam = int(request.form.get('nam'))
        ky = f"{nam:04d}-{thang:02d}"
        dao.lap_hoa_don(ma_hd=int(request.form.get('maHD')),
                        ky=ky,
                        dien_moi=int(request.form.get('dienMoi')),
                        nuoc_moi=int(request.form.get('nuocMoi')),
                        phi_phat_sinh=int(request.form.get('phiPhatSinh') or 0))
        flash('Lập hóa đơn thành công!', 'success')
    except (ValueError, TypeError) as e:
        flash(str(e), 'danger')
    return redirect('/hoa-don')

@app.route('/api/hoa-don/<int:ma_hoa_don>/pay', methods=['post'])
@login_required
def pay_hoa_don(ma_hoa_don):
    phuong_thuc = 'VietQR' if request.json.get('phuongThuc') == 'qr' else 'Tiền mặt'
    try:
        dao.thanh_toan_hoa_don(ma_hoa_don, phuong_thuc)
    except ValueError as ex:
        return {'status': 400, 'err_msg': str(ex)}
    except Exception as ex:
        return {'status': 500, 'err_msg': str(ex)}
    return {'status': 200, 'phuongThuc': phuong_thuc}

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
    except (ValueError, TypeError) as e:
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
@app.route('/thong-bao')
@login_required
def thong_bao_view():
    ds = dao.load_thong_bao(current_user.maND)
    chua_doc = {t.maTB for t in ds if not t.trangThaiDoc}
    dao.danh_dau_da_doc(current_user.maND)
    return render_template('thong_bao.html', thong_baos=ds, chua_doc=chua_doc)

@app.route('/api/thong-bao/da-doc', methods=['POST'])
@login_required
def api_danh_dau_da_doc():
    dao.danh_dau_da_doc(current_user.maND)
    return {'status': 200, 'soChuaDoc': 0}

@app.context_processor
def common_responses():
    return {
        'soChuaDoc': dao.count_unread_notifications(current_user.maND) if current_user.is_authenticated else 0,
        'thongBaoMoi': dao.load_thong_bao(current_user.maND, limit=5) if current_user.is_authenticated else []
    }

@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    app.run(debug=True)