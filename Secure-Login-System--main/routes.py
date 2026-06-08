from flask import render_template, url_for, flash, redirect, request, session, current_app
from flask_login import login_user, current_user, logout_user, login_required
from app import bcrypt, db
from models import User
from forms import RegistrationForm, LoginForm, Verify2FAForm, ChangePasswordForm
import pyotp
import qrcode
import io
import base64
from datetime import datetime, timedelta
from urllib.parse import urlparse, urljoin

def is_safe_url(target):
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc

@current_app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('home.html', title='Home')

@current_app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(fullname=form.fullname.data, username=form.username.data, email=form.email.data, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@current_app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter((User.email == form.identifier.data) | (User.username == form.identifier.data)).first()
        
        if user and user.is_locked():
            flash('Your account is temporarily locked due to too many failed login attempts. Please try again later.', 'danger')
            return render_template('login.html', title='Login', form=form)

        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            # Reset failed login attempts
            user.failed_login_attempts = 0
            user.account_locked_until = None
            db.session.commit()

            if user.two_factor_enabled:
                session['pending_2fa_user_id'] = user.id
                return redirect(url_for('verify_2fa'))
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            if not next_page or not is_safe_url(next_page):
                return redirect(url_for('dashboard'))
            return redirect(next_page)
        else:
            if user:
                user.failed_login_attempts += 1
                if user.failed_login_attempts >= current_app.config['MAX_LOGIN_ATTEMPTS']:
                    user.account_locked_until = datetime.utcnow() + current_app.config['LOCKOUT_DURATION']
                    flash('Too many failed attempts. Your account has been locked for 15 minutes.', 'danger')
                else:
                    flash(f'Login Unsuccessful. Please check identifier and password. Attempts remaining: {current_app.config["MAX_LOGIN_ATTEMPTS"] - user.failed_login_attempts}', 'danger')
                db.session.commit()
            else:
                flash('Login Unsuccessful. Please check identifier and password.', 'danger')
    return render_template('login.html', title='Login', form=form)

@current_app.route('/verify-2fa', methods=['GET', 'POST'])
def verify_2fa():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    user_id = session.get('pending_2fa_user_id')
    if not user_id:
        return redirect(url_for('login'))
        
    user = User.query.get(user_id)
    if not user or not user.two_factor_enabled:
        return redirect(url_for('login'))

    form = Verify2FAForm()
    if form.validate_on_submit():
        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(form.token.data):
            session.pop('pending_2fa_user_id', None)
            user.last_login = datetime.utcnow()
            db.session.commit()
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            if not next_page or not is_safe_url(next_page):
                return redirect(url_for('dashboard'))
            return redirect(next_page)
        else:
            flash('Invalid 2FA token. Please try again.', 'danger')
            
    return render_template('2fa_verify.html', title='Verify 2FA', form=form)

@current_app.route('/logout')
def logout():
    logout_user()
    session.clear()
    return redirect(url_for('login'))

@current_app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', title='Dashboard')

@current_app.route('/setup-2fa', methods=['GET', 'POST'])
@login_required
def setup_2fa():
    if current_user.two_factor_enabled:
        flash('Two-Factor Authentication is already enabled.', 'info')
        return redirect(url_for('dashboard'))

    if not current_user.two_factor_secret:
        current_user.two_factor_secret = pyotp.random_base32()
        db.session.commit()

    totp = pyotp.TOTP(current_user.two_factor_secret)
    provisioning_uri = totp.provisioning_uri(name=current_user.email, issuer_name='SecureLoginApp')

    # Generate QR Code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(provisioning_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')

    form = Verify2FAForm()
    if form.validate_on_submit():
        if totp.verify(form.token.data):
            current_user.two_factor_enabled = True
            db.session.commit()
            flash('Two-Factor Authentication has been successfully enabled!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid token. Please try again.', 'danger')

    return render_template('2fa_setup.html', title='Setup 2FA', form=form, qr_code=img_str)

@current_app.route('/disable-2fa', methods=['POST'])
@login_required
def disable_2fa():
    current_user.two_factor_enabled = False
    current_user.two_factor_secret = None
    db.session.commit()
    flash('Two-Factor Authentication has been disabled.', 'info')
    return redirect(url_for('dashboard'))

@current_app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if bcrypt.check_password_hash(current_user.password_hash, form.current_password.data):
            hashed_password = bcrypt.generate_password_hash(form.new_password.data).decode('utf-8')
            current_user.password_hash = hashed_password
            db.session.commit()
            flash('Your password has been successfully changed.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Incorrect current password.', 'danger')
    return render_template('change_password.html', title='Change Password', form=form)
