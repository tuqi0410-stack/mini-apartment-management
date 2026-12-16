from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from ccapp import config_local
app = Flask(__name__)
app.secret_key = 'ihv!guv!u#%#u%hq#ubvh%q#gygcfdxcfdnji'
app.config["SQLALCHEMY_DATABASE_URI"] = config_local.DB_URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'
login.login_message = 'Vui lòng đăng nhập để truy cập trang này!'
login.login_message_category = 'warning'
app.config['PAGE_SIZE'] = 8