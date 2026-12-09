from ccapp.models import QuanLy, ThongBao
import hashlib


def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    return QuanLy.query.filter(QuanLy.tenDangNhap == username.strip(), QuanLy.matKhau == password).first()


def get_user_by_id(user_id):
    return QuanLy.query.get(user_id)


def count_unread_notifications(ma_ql):
    return ThongBao.query.filter(ThongBao.maQL == ma_ql, ThongBao.trangThaiDoc == False).count()