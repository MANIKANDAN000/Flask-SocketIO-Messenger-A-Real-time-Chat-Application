from flask import render_template, redirect, url_for, flash, request
from flask.blueprints import Blueprint
from flask_login import login_user, logout_user, current_user, login_required
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, ValidationError

from .models import User, Room
from . import db

main = Blueprint('main', __name__)

# --- Forms ---
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

class CreateRoomForm(FlaskForm):
    room_name = StringField('Room Name', validators=[DataRequired()])
    submit = SubmitField('Create Room')

# --- Routes ---
@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    login_form = LoginForm(prefix="login")
    register_form = RegistrationForm(prefix="register")

    if login_form.validate_on_submit() and login_form.submit.data:
        user = User.query.filter_by(username=login_form.username.data).first()
        if user is None or not user.check_password(login_form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('main.login'))
        login_user(user, remember=True)
        return redirect(url_for('main.index'))

    if register_form.validate_on_submit() and register_form.submit.data:
        user = User(username=register_form.username.data)
        user.set_password(register_form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('main.login'))
        
    return render_template('login.html', title='Sign In', login_form=login_form, register_form=register_form)

@main.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@main.route('/', methods=['GET', 'POST'])
@login_required
def index():
    form = CreateRoomForm()
    if form.validate_on_submit():
        room_name = form.room_name.data
        if Room.query.filter_by(name=room_name).first() is None:
            new_room = Room(name=room_name)
            db.session.add(new_room)
            db.session.commit()
        return redirect(url_for('main.chat', room_name=room_name))
    
    rooms = Room.query.all()
    return render_template('index.html', form=form, rooms=rooms)

@main.route('/chat/<room_name>')
@login_required
def chat(room_name):
    room = Room.query.filter_by(name=room_name).first_or_404()
    return render_template('chat.html', room=room, user=current_user)