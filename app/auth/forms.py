from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, TextAreaField, FileField, SelectField
from wtforms.validators import InputRequired, EqualTo, Optional
from flask_babel import lazy_gettext as _

class RegisterForm(FlaskForm):
    username = StringField(_('Username'), [InputRequired(message=_('This field is required.'))])
    email = EmailField(_('Email'), [InputRequired(message=_('This field is required.'))])
    first_name = StringField(_('First name'), [InputRequired(message=_('This field is required.'))])
    last_name = StringField(_('Last name'), [InputRequired(message=_('This field is required.'))])
    password = PasswordField(_('Password'), [
        InputRequired(message=_('This field is required.')),
        EqualTo('confirm_password', message=_('Passwords must match.')),
    ])
    confirm_password = PasswordField(_('Confirm Password'), [
        InputRequired(message=_('This field is required.')),
        EqualTo('password', message=_('Passwords must match.')),
    ])

class LoginForm(FlaskForm):
    username = StringField(_('Username'), [InputRequired(message=_('This field is required.'))])
    password = PasswordField(_('Password'), [InputRequired(message=_('This field is required.'))])

class ChangeInformation(FlaskForm):
    name = StringField(_('First name'), [InputRequired(message=_('This field is required.'))])
    lastname = StringField(_('Last name'), [InputRequired(message=_('This field is required.'))])
    email = EmailField(_('Email'), [InputRequired(message=_('This field is required.'))])
    avatar = FileField(_('Profile photo'))

class ChangeAddress(FlaskForm):
    address = TextAreaField(_('Address'), [InputRequired(message=_('This field is required.'))])

class ChangePasswordForm(FlaskForm):
    username = StringField(_('Username'))
    password = PasswordField(_('Password'), [
        Optional(),
        EqualTo('confirm_password', message=_('Passwords must match.')),
    ])
    confirm_password = PasswordField(_('Confirm Password'), [
        Optional(),
        EqualTo('password', message=_('Passwords must match.')),
    ])

class UserSocialNetwork(FlaskForm):
    socialNetwork = StringField(_('Social network'), [Optional()])

class LangForm(FlaskForm):
    lang = SelectField(_('Language'), choices=[('ES', _('Spanish')), ('EN', _('English'))])