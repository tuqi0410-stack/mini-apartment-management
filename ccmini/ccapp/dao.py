from ccapp.models import NguoiDung, VaiTroEnum, ThongBao, HopDong, CanHo, HoaDon, ChiTietHoaDon, QuyDinh, KhachThue
import hashlib
from datetime import date, timedelta, datetime
from ccapp import db, app
from sqlalchemy import func
import calendar
from urllib.parse import quote
from ccapp.observer import HoaDonSubject, NguoiDungObserver


def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    return NguoiDung.query.filter(NguoiDung.tenDangNhap == username.strip(),
                                  NguoiDung.matKhau == password).first()


def get_user_by_id(user_id):
    return NguoiDung.query.get(user_id)


def count_unread_notifications(ma_nd):
    return ThongBao.query.filter(ThongBao.maND == ma_nd, ThongBao.trangThaiDoc == False).count()


def load_hoa_don(thang=None, nam=None, trang_thai=None):
    query = (db.session.query(HoaDon, HopDong.maCan, KhachThue.hoTen)
             .join(HopDong, HoaDon.maHD == HopDong.maHD)
             .join(KhachThue, HopDong.maKhach == KhachThue.maKhach))
    if thang:
        query = query.filter(HoaDon.kyHoaDon.endswith(f"-{int(thang):02d}"))
    if nam:
        query = query.filter(HoaDon.kyHoaDon.startswith(f"{int(nam):04d}-"))
    if trang_thai:
        query = query.filter(HoaDon.trangThaiThanhToan == trang_thai)
    return query.order_by(HoaDon.maHoaDon.desc()).all()


def load_hop_dong_con_hieu_luc():
    return (db.session.query(HopDong.maHD, HopDong.maCan, KhachThue.hoTen,
                             CanHo.chiSoDienHienTai, CanHo.chiSoNuocHienTai)
            .join(KhachThue, HopDong.maKhach == KhachThue.maKhach)
            .join(CanHo, HopDong.maCan == CanHo.maCan)
            .filter(HopDong.trangThai == 'Còn hiệu lực').all())


def ap_dung_phi_phat_qua_han():
    han_chot = date.today() - timedelta(days=15)
    qd = QuyDinh.get_instance()
    da_co_phat = (db.session.query(ChiTietHoaDon.maHoaDon)
                  .filter(ChiTietHoaDon.loaiPhi == 'Phí phạt quá hạn'))
    qua_han = HoaDon.query.filter(HoaDon.trangThaiThanhToan == 'Chưa thanh toán',
                                  HoaDon.ngayLap < han_chot,
                                  ~HoaDon.maHoaDon.in_(da_co_phat)).all()
    if qua_han:
        for h in qua_han:
            ct_phat = ChiTietHoaDon(maHoaDon=h.maHoaDon, loaiPhi='Phí phạt quá hạn',
                                    soLuong=1, donGia=qd.mucPhiPhatQuaHan,
                                    thanhTien=qd.mucPhiPhatQuaHan)
            h.tongTien += qd.mucPhiPhatQuaHan
            db.session.add(ct_phat)
        db.session.commit()


def lap_hoa_don(ma_hd, ky, dien_moi, nuoc_moi, phi_phat_sinh):
    hd = HopDong.query.get(ma_hd)
    can = hd.canHo
    qd = QuyDinh.get_instance()

    if HoaDon.query.filter(HoaDon.maHD == ma_hd, HoaDon.kyHoaDon == ky).first():
        raise ValueError('Hợp đồng này đã có hóa đơn của kỳ ' + ky + '!')
    if dien_moi < can.chiSoDienHienTai or nuoc_moi < can.chiSoNuocHienTai:
        raise ValueError('Chỉ số mới không được nhỏ hơn chỉ số cũ!')
    if phi_phat_sinh < 0:
        raise ValueError('Phí phát sinh không được âm!')

    so_dien = dien_moi - can.chiSoDienHienTai
    so_nuoc = nuoc_moi - can.chiSoNuocHienTai
    tien_dien = so_dien * qd.donGiaDien
    tien_nuoc = so_nuoc * qd.donGiaNuoc
    phi_dich_vu = qd.donGiaPhiDichVu * hd.soNguoiO
    tong = hd.giaThue + tien_dien + tien_nuoc + phi_dich_vu + phi_phat_sinh

    hoa_don = HoaDon(maHD=ma_hd, kyHoaDon=ky, tongTien=tong, ngayLap=date.today())
    db.session.add(hoa_don)
    db.session.flush()

    chi_tiets = [
        ChiTietHoaDon(maHoaDon=hoa_don.maHoaDon, loaiPhi='Tiền phòng',
                      soLuong=1, donGia=hd.giaThue, thanhTien=hd.giaThue),
        ChiTietHoaDon(maHoaDon=hoa_don.maHoaDon, loaiPhi='Tiền điện',
                      chiSoCu=can.chiSoDienHienTai, chiSoMoi=dien_moi,
                      soLuong=so_dien, donGia=qd.donGiaDien, thanhTien=tien_dien),
        ChiTietHoaDon(maHoaDon=hoa_don.maHoaDon, loaiPhi='Tiền nước',
                      chiSoCu=can.chiSoNuocHienTai, chiSoMoi=nuoc_moi,
                      soLuong=so_nuoc, donGia=qd.donGiaNuoc, thanhTien=tien_nuoc),
        ChiTietHoaDon(maHoaDon=hoa_don.maHoaDon, loaiPhi='Phí dịch vụ',
                      soLuong=hd.soNguoiO, donGia=qd.donGiaPhiDichVu, thanhTien=phi_dich_vu),
    ]
    if phi_phat_sinh > 0:
        chi_tiets.append(ChiTietHoaDon(maHoaDon=hoa_don.maHoaDon, loaiPhi='Phí phát sinh',
                                       soLuong=1, donGia=phi_phat_sinh, thanhTien=phi_phat_sinh))

    can.chiSoDienHienTai = dien_moi
    can.chiSoNuocHienTai = nuoc_moi
    db.session.add_all(chi_tiets)
    db.session.commit()


def load_quy_dinh():
    return QuyDinh.get_instance()


def cap_nhat_quy_dinh(dien, nuoc, dich_vu, nguoi_toi_da, phi_phat, gia_thue):
    if min(dien, nuoc, dich_vu, phi_phat, gia_thue) < 0 or nguoi_toi_da < 1:
        raise ValueError('Giá trị không hợp lệ: không được âm, số người tối đa phải từ 1!')
    qd = QuyDinh.get_instance()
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


def thong_ke_tinh_trang_phong():
    rows = (db.session.query(CanHo.tinhTrang, func.count(CanHo.maCan))
            .group_by(CanHo.tinhTrang).all())
    tk = {tinh_trang: so_luong for tinh_trang, so_luong in rows}
    dang_thue = tk.get('Đang thuê', 0)
    trong = tk.get('Trống', 0)
    tong_phong = sum(tk.values())

    return {
        'tong_phong': tong_phong,
        'dang_thue': dang_thue,
        'trong': trong,
        'ti_le_thue': round(dang_thue * 100 / tong_phong, 1) if tong_phong > 0 else 0,
        'ti_le_trong': round(trong * 100 / tong_phong, 1) if tong_phong > 0 else 0
    }


def cong_thang(ky, offset):
    nam, thang = map(int, ky.split('-'))
    tong_thang = nam * 12 + (thang - 1) + offset
    return f"{tong_thang // 12:04d}-{tong_thang % 12 + 1:02d}"


def danh_sach_thang(tu_thang, den_thang):
    y1, m1 = map(int, tu_thang.split('-'))
    y2, m2 = map(int, den_thang.split('-'))
    start = y1 * 12 + (m1 - 1)
    end = y2 * 12 + (m2 - 1)
    return [f"{t // 12:04d}-{t % 12 + 1:02d}" for t in range(start, end + 1)]


def lay_khoang_mac_dinh_6_thang():
    den_thang = date.today().strftime('%Y-%m')
    tu_thang = cong_thang(den_thang, -5)
    return tu_thang, den_thang


def thong_ke_doanh_thu(tu_thang=None, den_thang=None):
    mac_dinh_tu, mac_dinh_den = lay_khoang_mac_dinh_6_thang()

    if not tu_thang and not den_thang:
        tu_thang, den_thang = mac_dinh_tu, mac_dinh_den
    elif tu_thang and not den_thang:
        den_thang = mac_dinh_den if tu_thang <= mac_dinh_den else tu_thang
    elif den_thang and not tu_thang:
        tu_thang = cong_thang(den_thang, -5)

    if tu_thang > den_thang:
        raise ValueError('Khoảng thời gian không hợp lệ!')

    ds_ky = danh_sach_thang(tu_thang, den_thang)

    rows = (db.session.query(HoaDon.kyHoaDon, func.sum(ChiTietHoaDon.thanhTien))
            .join(ChiTietHoaDon, ChiTietHoaDon.maHoaDon == HoaDon.maHoaDon)
            .filter(HoaDon.trangThaiThanhToan == 'Đã thanh toán',
                    HoaDon.kyHoaDon >= tu_thang,
                    HoaDon.kyHoaDon <= den_thang)
            .group_by(HoaDon.kyHoaDon)
            .all())

    du_lieu_map = {ky: int(tong or 0) for ky, tong in rows}
    labels = [f"Tháng {int(ky.split('-')[1])}/{ky.split('-')[0]}" for ky in ds_ky]
    values = [du_lieu_map.get(ky, 0) for ky in ds_ky]

    tu_nam_so, tu_thang_so = map(int, tu_thang.split('-'))
    den_nam_so, den_thang_so = map(int, den_thang.split('-'))

    return {
        'tu_thang': tu_thang_so,
        'tu_nam': tu_nam_so,
        'den_thang': den_thang_so,
        'den_nam': den_nam_so,
        'tu_hien_thi': f"Tháng {tu_thang_so}/{tu_nam_so}",
        'den_hien_thi': f"Tháng {den_thang_so}/{den_nam_so}",
        'labels': labels,
        'values': values,
        'co_du_lieu': any(v > 0 for v in values)
    }


def doanh_thu_thang_hien_tai():
    ky_hien_tai = date.today().strftime('%Y-%m')
    tong = (db.session.query(func.sum(ChiTietHoaDon.thanhTien))
            .join(HoaDon, ChiTietHoaDon.maHoaDon == HoaDon.maHoaDon)
            .filter(HoaDon.trangThaiThanhToan == 'Đã thanh toán',
                    HoaDon.kyHoaDon == ky_hien_tai)
            .scalar())
    return int(tong or 0)


def loc_hop_dong_sap_het_han(so_ngay=30):
    hom_nay = date.today()
    han = hom_nay + timedelta(days=so_ngay)
    return (db.session.query(HopDong, KhachThue.hoTen)
            .join(KhachThue, HopDong.maKhach == KhachThue.maKhach)
            .filter(HopDong.trangThai == 'Còn hiệu lực',
                    HopDong.ngayKetThuc >= hom_nay,
                    HopDong.ngayKetThuc <= han))


def lay_hop_dong_sap_het_han(so_ngay=30, page=1, page_size=3):
    start = (page - 1) * page_size
    return (loc_hop_dong_sap_het_han(so_ngay)
            .order_by(HopDong.ngayKetThuc.asc())
            .slice(start, start + page_size)
            .all())


def dem_hop_dong_sap_het_han(so_ngay=30):
    return loc_hop_dong_sap_het_han(so_ngay).count()


def load_hop_dong(trang_thai=None):
    query = (db.session.query(HopDong, KhachThue, CanHo)
             .join(KhachThue, HopDong.maKhach == KhachThue.maKhach)
             .join(CanHo, HopDong.maCan == CanHo.maCan))
    if trang_thai:
        query = query.filter(HopDong.trangThai == trang_thai)
    return query.order_by(HopDong.maHD.desc()).all()


def load_can_ho_trong():
    return CanHo.query.filter(CanHo.tinhTrang == 'Trống').order_by(CanHo.maCan).all()


def lap_hop_dong(ma_can, ho_ten, cccd, sdt, so_nguoi_o, ngay_bat_dau, thoi_han_thang, tien_coc):
    can = CanHo.query.get(ma_can)
    qd = QuyDinh.get_instance()

    if not can or can.tinhTrang != 'Trống':
        raise ValueError('Căn hộ không hợp lệ hoặc đang được thuê!')
    if so_nguoi_o < 1 or so_nguoi_o > qd.soNguoiToiDa:
        raise ValueError(f'Số người ở phải từ 1 đến {qd.soNguoiToiDa} người theo quy định!')
    if thoi_han_thang < 1 or tien_coc <= 0:
        raise ValueError('Thời hạn thuê và tiền đặt cọc phải lớn hơn 0!')

    ngay_bd = datetime.strptime(ngay_bat_dau, '%Y-%m-%d').date()
    tong_thang = ngay_bd.month - 1 + thoi_han_thang
    nam_kt = ngay_bd.year + tong_thang // 12
    thang_kt = tong_thang % 12 + 1
    ngay_kt = date(nam_kt, thang_kt, min(ngay_bd.day, calendar.monthrange(nam_kt, thang_kt)[1]))

    khach = KhachThue.query.filter(KhachThue.cccd == cccd.strip()).first()
    if not khach:
        khach = KhachThue(hoTen=ho_ten.strip(), cccd=cccd.strip(), sdt=sdt.strip())
        db.session.add(khach)
        db.session.flush()

    hd = HopDong(maCan=ma_can, maKhach=khach.maKhach, ngayBatDau=ngay_bd,
                 thoiHanThang=thoi_han_thang, ngayKetThuc=ngay_kt,
                 soNguoiO=so_nguoi_o, tienCoc=tien_coc, giaThue=qd.giaThuePhong)
    can.tinhTrang = 'Đang thuê'

    db.session.add(hd)
    db.session.commit()


def thanh_ly_hop_dong(ma_hd):
    hd = HopDong.query.get(ma_hd)
    if not hd:
        raise ValueError('Không tìm thấy hợp đồng!')
    if hd.trangThai != 'Còn hiệu lực':
        raise ValueError('Hợp đồng này đã được thanh lý trước đó!')

    hd.trangThai = 'Đã thanh lý'
    hd.canHo.tinhTrang = 'Trống'
    db.session.commit()


def _cau_hinh_vietqr():
    try:
        from ccapp import config_local as c
    except ImportError:
        c = None
    return (getattr(c, 'VIETQR_BANK_ID', 'vcb'),
            getattr(c, 'VIETQR_ACCOUNT_NO', '19088232384150'),
            getattr(c, 'VIETQR_ACCOUNT_NAME', 'TRAN PHAM THIEN QUI'))


def so_tien_can_thu(hoa_don):
    return hoa_don.tongTien


def tao_url_qr(hoa_don):
    bank, so_tk, ten_tk = _cau_hinh_vietqr()
    noi_dung = f'HDN{hoa_don.maHoaDon:03d} {hoa_don.hopDong.maCan} {hoa_don.kyHoaDon}'
    return (f'https://img.vietqr.io/image/{bank}-{so_tk}-compact2.png'
            f'?amount={so_tien_can_thu(hoa_don)}'
            f'&addInfo={quote(noi_dung)}&accountName={quote(ten_tk)}')


def get_hoa_don(ma_hoa_don):
    return HoaDon.query.get(ma_hoa_don)


def thanh_toan_hoa_don(ma_hoa_don, phuong_thuc):
    if phuong_thuc not in ('Tiền mặt', 'VietQR'):
        raise ValueError('Phương thức thanh toán không hợp lệ!')
    hd = HoaDon.query.get(ma_hoa_don)
    if not hd:
        raise ValueError('Không tìm thấy hóa đơn!')
    if hd.trangThaiThanhToan == 'Đã thanh toán':
        raise ValueError('Hóa đơn này đã được thanh toán trước đó!')

    hd.trangThaiThanhToan = 'Đã thanh toán'
    hd.ngayThanhToan = datetime.now()
    hd.phuongThucThanhToan = phuong_thuc
    if phuong_thuc == 'VietQR':
        hd.hinhAnhQR = tao_url_qr(hd)
        hd.maGiaoDich = 'GD' + datetime.now().strftime('%Y%m%d%H%M%S') + f'{hd.maHoaDon:03d}'

    subject = HoaDonSubject()
    for nd in NguoiDung.query.all():
        subject.dangKyObserver(NguoiDungObserver(nd.maND))
    subject.phatSuKienThanhToan(hd, phuong_thuc)
    db.session.commit()


def load_thong_bao(ma_nd, limit=None):
    q = ThongBao.query.filter(ThongBao.maND == ma_nd).order_by(ThongBao.ngayTao.desc(), ThongBao.maTB.desc())
    return q.limit(limit).all() if limit else q.all()


def danh_dau_da_doc(ma_nd):
    ThongBao.query.filter(ThongBao.maND == ma_nd, ThongBao.trangThaiDoc == False) \
        .update({ThongBao.trangThaiDoc: True})
    db.session.commit()
