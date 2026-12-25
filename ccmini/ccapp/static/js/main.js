let hdDangChon = null;
let ptDangChon = null;

function payHoaDon(maHoaDon, phuongThuc, maCan = '') {
    hdDangChon = maHoaDon;
    ptDangChon = phuongThuc;

    let tenPT = phuongThuc === 'qr' ? 'chuyển khoản VietQR' : 'Tiền mặt';
    let maHDN = 'HDN' + String(maHoaDon).padStart(3, '0');
    let textCan = maCan ? ` (căn hộ <strong>${maCan}</strong>)` : '';

    document.getElementById('noiDungXacNhanTT').innerHTML =
        `Bạn có chắc chắn muốn thanh toán hóa đơn <strong>${maHDN}</strong>${textCan} bằng hình thức <strong>${tenPT}</strong> không?`;

    let errBox = document.getElementById('loiThanhToan');
    errBox.classList.add('d-none');

    let elChiTiet = document.getElementById('chiTietHoaDon' + maHoaDon);
    let modalChiTiet = bootstrap.Modal.getInstance(elChiTiet);

    let elXacNhan = document.getElementById('modalXacNhanThanhToan');
    let modalXacNhan = bootstrap.Modal.getInstance(elXacNhan) || new bootstrap.Modal(elXacNhan);

    if (modalChiTiet) {
        elChiTiet.addEventListener('hidden.bs.modal', function () {
            modalXacNhan.show();
        }, { once: true });
        modalChiTiet.hide();
    } else {
        modalXacNhan.show();
    }
}

function xacNhanPayHoaDon() {
    fetch(`/api/hoa-don/${hdDangChon}/pay`, {
        method: 'post',
        body: JSON.stringify({'phuongThuc': ptDangChon}),
        headers: {'Content-Type': 'application/json'}
    }).then(res => res.json()).then(data => {
        if (data.status === 200) {
            location.reload();
        } else {
            let errBox = document.getElementById('loiThanhToan');
            errBox.innerText = data.err_msg;
            errBox.classList.remove('d-none');
        }
    });
}