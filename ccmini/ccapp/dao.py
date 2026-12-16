from ccapp.models import NguoiDung, VaiTroEnum, ThongBao, HopDong, CanHo, HoaDon, QuyDinh
import hashlib
from datetime import date, timedelta
from ccapp import db, app


def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    return NguoiDung.query.filter(NguoiDung.tenDangNhap == username.strip(),
                                  NguoiDung.matKhau == password).first()


def get_user_by_id(user_id):
    return NguoiDung.query.get(user_id)


def count_unread_notifications(ma_nd):
    return ThongBao.query.filter(ThongBao.maND == ma_nd, ThongBao.trangThaiDoc == False).count()


def load_hoa_don(ky=None, trang_thai=None):
    query = HoaDon.query
    if ky:
        query = query.filter(HoaDon.kyHoaDon == ky)
    if trang_thai:
        query = query.filter(HoaDon.trangThaiThanhToan == trang_thai)
    return query.order_by(HoaDon.maHoaDon.desc()).all()


def load_hop_dong_con_hieu_luc():
    return HopDong.query.filter(HopDong.trangThai == 'Còn hiệu lực').all()

def ap_dung_phi_phat_qua_han():
    han_chot = date.today() - timedelta(days=15)
    qd = QuyDinh.query.get(1)
    qua_han = HoaDon.query.filter(HoaDon.trangThaiThanhToan == 'Chưa thanh toán',
                                  HoaDon.ngayLap < han_chot,
                                  HoaDon.phiPhat == 0).all()
    for h in qua_han:
        h.phiPhat = qd.mucPhiPhatQuaHan
    db.session.commit()

def lap_hoa_don(ma_hd, ky, dien_moi, nuoc_moi, phi_phat_sinh):
    hd = HopDong.query.get(ma_hd)
    can = hd.canHo
    qd = QuyDinh.query.get(1)

    if HoaDon.query.filter(HoaDon.maHD == ma_hd, HoaDon.kyHoaDon == ky).first():
        raise ValueError('Hợp đồng này đã có hóa đơn của kỳ ' + ky + '!')
    if dien_moi < can.chiSoDienHienTai or nuoc_moi < can.chiSoNuocHienTai:
        raise ValueError('Chỉ số mới không được nhỏ hơn chỉ số cũ!')

    tien_dien = (dien_moi - can.chiSoDienHienTai) * qd.donGiaDien
    tien_nuoc = (nuoc_moi - can.chiSoNuocHienTai) * qd.donGiaNuoc
    phi_dich_vu = qd.donGiaPhiDichVu * hd.soNguoiO

    hoa_don = HoaDon(maHD=ma_hd, kyHoaDon=ky,
                     chiSoDienCu=can.chiSoDienHienTai, chiSoDienMoi=dien_moi,
                     chiSoNuocCu=can.chiSoNuocHienTai, chiSoNuocMoi=nuoc_moi,
                     tienPhong=hd.giaThue, tienDien=tien_dien, tienNuoc=tien_nuoc,
                     phiDichVu=phi_dich_vu, phiPhatSinh=phi_phat_sinh,
                     tongTien=hd.giaThue + tien_dien + tien_nuoc + phi_dich_vu + phi_phat_sinh,
                     ngayLap=date.today())

    can.chiSoDienHienTai = dien_moi
    can.chiSoNuocHienTai = nuoc_moi
    db.session.add(hoa_don)
    db.session.commit()

def load_quy_dinh():
    return QuyDinh.query.get(1)

def cap_nhat_quy_dinh(dien, nuoc, dich_vu, nguoi_toi_da, phi_phat, gia_thue):
    if min(dien, nuoc, dich_vu, phi_phat, gia_thue) < 0 or nguoi_toi_da < 1:
        raise ValueError('Giá trị không hợp lệ: không được âm, số người tối đa phải từ 1!')
    qd = QuyDinh.query.get(1)
    qd.donGiaDien = dien
    qd.donGiaNuoc = nuoc
    qd.donGiaPhiDichVu = dich_vu
    qd.soNguoiToiDa = nguoi_toi_da
    qd.mucPhiPhatQuaHan = phi_phat
    qd.giaThuePhong = gia_thue
    db.session.commit()

def doi_mat_khau(ma_nd, mk_cu, mk_moi, mk_xac_nhan):
    nd = NguoiDung.query.get(ma_nd)
    mk_cu = str(hashlib.md5(mk_cu.strip().encode('utf-8')).hexdigest())

    if nd.matKhau != mk_cu:
        raise ValueError('Mật khẩu cũ không đúng!')
    if mk_moi != mk_xac_nhan:
        raise ValueError('Mật khẩu xác nhận không khớp!')

    nd.matKhau = str(hashlib.md5(mk_moi.strip().encode('utf-8')).hexdigest())
    db.session.commit()

def loc_can_ho(kw=None, tinh_trang=None):
    query = CanHo.query
    if kw:
        query = query.filter(CanHo.maCan.contains(kw))
    if tinh_trang:
        query = query.filter(CanHo.tinhTrang == tinh_trang)
    return query


def load_can_ho(kw=None, tinh_trang=None, page=1):
    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size
    return loc_can_ho(kw, tinh_trang).order_by(CanHo.maCan).slice(start, start + page_size).all()


def count_can_ho(kw=None, tinh_trang=None):
    return loc_can_ho(kw, tinh_trang).count()

def check_existing_username(username):
    return NguoiDung.query.filter(NguoiDung.tenDangNhap == username.strip()).first()


def add_nguoi_dung(ho_ten, username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    nd = NguoiDung(hoTen=ho_ten.strip(), tenDangNhap=username.strip(),
                   matKhau=password, vaiTro=VaiTroEnum.QUAN_LY)
    db.session.add(nd)
    db.session.commit()