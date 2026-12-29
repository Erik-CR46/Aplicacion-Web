from flask_wtf import FlaskForm
from wtforms import StringField, FileField, SelectField, HiddenField, IntegerField
from wtforms.validators import InputRequired, Length
from flask_babel import lazy_gettext as _

class Task(FlaskForm):
    model = StringField(_('Model'), validators=[InputRequired(message=_('This field is required.'))])
    km = IntegerField(_('Mileage'))
    cv = IntegerField(_('Horsepower'))
    price = IntegerField(_('Price'))
    place = StringField(_('Location'))
    gasoline = SelectField(_('Fuel'), choices=[], coerce=int)
    file = FileField(_('File'))
    brand = SelectField(_('Brand'), choices=[], coerce=int)

class TaskTagAdd(FlaskForm):
    tag = SelectField(_('Tag'), choices=[])

class TaskTagRemove(FlaskForm):
    tag = HiddenField(_('Tag'))

class BrandForm(FlaskForm):
    name = StringField(
        _('Brand'),
        validators=[
            InputRequired(message=_('This field is required.')),
            Length(max=255),
        ],
    )

class TagForm(FlaskForm):
    name = StringField(
        _('Tag'),
        validators=[
            InputRequired(message=_('This field is required.')),
            Length(max=255),
        ],
    )

class GasolineForm(FlaskForm):
    name = StringField(
        _('Fuel type'),
        validators=[
            InputRequired(message=_('This field is required.')),
            Length(max=255),
        ],
    )

class DeleteForm(FlaskForm):
    pass
