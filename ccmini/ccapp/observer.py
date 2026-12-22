"""Observer Pattern: ISubject phát sự kiện, IObserver nhận và tạo ThongBao."""
from abc import ABC, abstractmethod


class IObserver(ABC):
    @abstractmethod
    def update(self, su_kien):
        """Nhận sự kiện từ Subject. su_kien: dict(tieuDe, noiDung, loaiTB)."""


class ISubject(ABC):
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, su_kien):
        for ob in self._observers:
            ob.update(su_kien)


class NguoiDungObserver(IObserver):


    def __init__(self, ma_nd):
        self.ma_nd = ma_nd

    def update(self, su_kien):
        from ccapp import db
        from ccapp.models import ThongBao
        db.session.add(ThongBao(maND=self.ma_nd,
                                tieuDe=su_kien['tieuDe'],
                                noiDung=su_kien['noiDung'],
                                loaiTB=su_kien['loaiTB']))


class HoaDonSubject(ISubject):

    def phat_su_kien_thanh_toan(self, hoa_don, phuong_thuc):
        self.notify({
            'tieuDe': 'Hóa đơn đã thanh toán',
            'noiDung': f'Hóa đơn HDN{hoa_don.maHoaDon:03d} (căn {hoa_don.hopDong.maCan}, '
                       f'kỳ {hoa_don.kyHoaDon}) đã được thanh toán bằng {phuong_thuc}.',
            'loaiTB': 'Thanh toán'
        })
