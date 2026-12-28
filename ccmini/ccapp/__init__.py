from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = 'ihv!guv!u#%#u%hq#ubvh%q#gygcfdxcfdnji'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://2Y6woPxibdyrRN9.root:QyypZgUivkMBI8hp@gateway01.ap-northeast-1.prod.aws.tidbcloud.com:4000/chungcumini?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['PAGE_SIZE'] = 8

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'
login.login_message = 'Vui lòng đăng nhập để truy cập trang này!'
login.login_message_category = 'warning'

from ccapp import index