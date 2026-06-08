from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Regexp
from models import User
import re

class RegistrationForm(FlaskForm):
    fullname = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=2, max=50), 
        Regexp(r'^[\w.@+-]+$', message='Username can only contain letters, numbers, and certain special characters.')
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=8, message="Password must be at least 8 characters long.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose a different one.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already in use. Please choose a different one or log in.')
            
    def validate_password(self, password):
        if not re.search(r"[a-z]", password.data):
            raise ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r"[A-Z]", password.data):
            raise ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r"[0-9]", password.data):
            raise ValidationError("Password must contain at least one number.")

class LoginForm(FlaskForm):
    identifier = StringField('Username or Email', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class Verify2FAForm(FlaskForm):
    token = StringField('Authentication Token', validators=[
        DataRequired(), 
        Length(min=6, max=6, message="Token must be 6 digits.")
    ])
    submit = SubmitField('Verify')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[
        DataRequired(), 
        Length(min=8, message="Password must be at least 8 characters long.")
    ])
    confirm_new_password = PasswordField('Confirm New Password', validators=[
        DataRequired(), 
        EqualTo('new_password', message="Passwords must match.")
    ])
    submit = SubmitField('Change Password')

    def validate_new_password(self, new_password):
        if not re.search(r"[a-z]", new_password.data):
            raise ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r"[A-Z]", new_password.data):
            raise ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r"[0-9]", new_password.data):
            raise ValidationError("Password must contain at least one number.")
