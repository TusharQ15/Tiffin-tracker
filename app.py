"""Tiffin Tracker — A web app for managing tiffin (lunch box) orders."""

import os
from datetime import datetime

from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFProtect
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms import SelectField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, NumberRange
from werkzeug.security import generate_password_hash, check_password_hash


# ---------------------------------------------------------------------------
# App Factory
# ---------------------------------------------------------------------------

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


def create_app():
    app = Flask(__name__)
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'tiffin.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    CSRFProtect(app)

    # Register all routes
    register_routes(app)

    # Create tables + seed admin user
    with app.app_context():
        db.create_all()
        seed_admin()

    return app


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(20), default='')
    address = db.Column(db.Text, default='')
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    orders = db.relationship('Order', backref='customer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    meal = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    delivery_time = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Received')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    STATUS_OPTIONS = ['Received', 'Preparing', 'On the way', 'Delivered', 'Cancelled']


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def seed_admin():
    """Create default admin user if it doesn't exist."""
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@tiffin.local',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()


# ---------------------------------------------------------------------------
# Forms
# ---------------------------------------------------------------------------

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already taken.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('Email already registered.')


class OrderForm(FlaskForm):
    meal = SelectField('Meal Type', choices=[
        ('Veg Thali', 'Veg Thali — ₹80'),
        ('Non-Veg Thali', 'Non-Veg Thali — ₹120'),
        ('Special Thali', 'Special Thali — ₹150'),
        ('Diet Thali', 'Diet Thali — ₹100'),
        ('Mini Thali', 'Mini Thali — ₹60'),
    ], validators=[DataRequired()])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1, max=20)])
    address = TextAreaField('Delivery Address', validators=[DataRequired(), Length(min=10)])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    delivery_time = SelectField('Delivery Time', choices=[
        ('12:00 PM', '12:00 PM — Lunch'),
        ('1:00 PM', '1:00 PM'),
        ('7:00 PM', '7:00 PM — Dinner'),
        ('8:00 PM', '8:00 PM'),
    ], validators=[DataRequired()])
    submit = SubmitField('Place Order')


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

def register_routes(app):

    @app.route('/')
    def index():
        return render_template('index.html')

    # --- Auth ---

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember.data)
                flash(f'Welcome back, {user.username}!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            flash('Invalid username or password.', 'danger')
        return render_template('login.html', form=form)

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = RegisterForm()
        if form.validate_on_submit():
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Account created! You can now log in.', 'success')
            return redirect(url_for('login'))
        return render_template('register.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('index'))

    # --- Orders ---

    @app.route('/order', methods=['GET', 'POST'])
    @login_required
    def place_order():
        form = OrderForm()
        if form.validate_on_submit():
            order = Order(
                user_id=current_user.id,
                meal=form.meal.data,
                quantity=form.quantity.data,
                address=form.address.data,
                phone=form.phone.data,
                delivery_time=form.delivery_time.data,
            )
            db.session.add(order)
            db.session.commit()
            flash('Order placed successfully!', 'success')
            return redirect(url_for('profile'))
        return render_template('order.html', form=form)

    # --- Profile ---

    @app.route('/profile')
    @login_required
    def profile():
        orders = Order.query.filter_by(user_id=current_user.id)\
                     .order_by(Order.created_at.desc()).all()
        return render_template('profile.html', orders=orders)

    # --- Admin ---

    @app.route('/admin')
    @login_required
    def admin_dashboard():
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        users = User.query.order_by(User.created_at.desc()).all()
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return render_template('admin.html', users=users, orders=orders)

    @app.route('/admin/update-status/<int:order_id>', methods=['POST'])
    @login_required
    def update_order_status(order_id):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        order = Order.query.get_or_404(order_id)
        new_status = request.form.get('status')
        if new_status in Order.STATUS_OPTIONS:
            order.status = new_status
            db.session.commit()
            flash(f'Order #{order.id} updated to {new_status}.', 'success')
        return redirect(url_for('admin_dashboard'))


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
