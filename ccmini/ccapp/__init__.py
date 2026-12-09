from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = 'ihv!guv!u#%#u%hq#ubvh%q#gygcfdxcfdnji'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Khiemyt.1432@localhost/chungcumini?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'
login.login_message = 'Vui lòng đăng nhập để truy cập trang này!'
login.login_message_category = 'warning'