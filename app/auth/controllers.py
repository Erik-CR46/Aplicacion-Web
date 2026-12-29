import uuid
from datetime import datetime
from flask_login import current_user, login_user, logout_user, login_required
from flask_jwt_extended import create_access_token
from flask import flash, g, Blueprint, redirect, render_template, url_for, request, jsonify, session
from flask_babel import gettext
from app import login_manager, db, config
from app.auth.models import LangChoices, User, Roles
from app.auth.forms import LoginForm, RegisterForm, ChangeInformation, ChangeAddress, ChangePasswordForm, LangForm
from app.auth.helpers import authenticate
from app.auth import operations
from app.tasks import operations as file_operations
from app.util.confirmation import generate_confirmation_token, confirm_token
from werkzeug.utils import secure_filename

authRoute = Blueprint('auth', __name__)


# Flask-Login llama automáticamente a esta función cuando necesita
# reconstruir el usuario guardado en la sesión del navegador.
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Se ejecuta antes de cualquier ruta de este blueprint.
# `g.user` permite acceder al usuario actual durante la petición.
@authRoute.before_request
def get_current_user():
    g.user = current_user

# GET: muestra el formulario de registro.
# POST: valida el formulario y crea un usuario en la base de datos.
@authRoute.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        flash(gettext('You are already logged in.'), 'info')
        return redirect(url_for('tasks.index'))
    
    form = RegisterForm()
    login_form = LoginForm()
    if form.validate_on_submit():
        # Estos datos vienen de RegisterForm, que recibe el formulario HTML.
        username = form.username.data
        email = form.email.data.strip()
        password = form.password.data
        

        # Evita registrar dos usuarios con el mismo nombre.
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash(gettext('Username already exists. Please choose a different one.'), 'danger')
            return render_template(
                'user/index.html',
                form=login_form,
                register_form=form,
                active_form='register',
            )

        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            flash(gettext('That email address is already registered. Please use another one.'), 'danger')
            return render_template(
                'user/index.html',
                form=login_form,
                register_form=form,
                active_form='register',
            )

        # User es el modelo SQLAlchemy que representa la tabla de usuarios.
        user = User(username=username, password=password)
        user.email = email
        user.first_name = form.first_name.data.strip()
        user.last_name = form.last_name.data.strip()
        user.role_id = Roles.query.filter_by(name='user').one().id
        db.session.add(user)
        db.session.commit()
        
        # TODO send email
        token = generate_confirmation_token(user.email)
        print(token)

        flash(gettext('Registration successful! You can now log in.'), 'success')
        return redirect(url_for('auth.login'))
    else:
        if form.errors:
            flash(gettext('Form validation failed. Please check your input.'), 'danger')
    return render_template(
        'user/index.html',
        form=login_form,
        register_form=form,
        active_form='register',
    )

@authRoute.route('/login', methods=['GET', 'POST'])
def login():

    if current_user.is_authenticated:
        flash(gettext('You are already logged in.'), 'info')
        return redirect(url_for('tasks.index'))
    
    form = LoginForm()
    register_form = RegisterForm()
    if form.validate_on_submit():
        # Los datos validados proceden del formulario de login.
        username = form.username.data
        password = form.password.data

        # Busca el usuario y comprueba la contraseña almacenada.
        existing_user = User.query.filter_by(username=username).first()
        
        if not(existing_user and existing_user.check_password(password)):
            flash(gettext('Invalid username or password.'), 'danger')
            return render_template(
                'user/index.html',
                form=form,
                register_form=register_form,
                active_form='login',
            )

        # Función de Flask-Login: guarda el usuario en la sesión.
        login_user(existing_user)
        session['user'] = existing_user.serialize
        flash(gettext('You have successfully logged in.'), 'success')
        return redirect(url_for('tasks.index'))


    if form.errors:
        flash(gettext('Form validation failed. Please check your input.'), 'danger')
    return render_template(
        'user/index.html',
        form=form,
        register_form=register_form,
        active_form='login',
    )

@authRoute.route('/confirm_email/<token>', methods=['GET'])
@login_required
def confirm_email(token):
    print('ey')
    try:
        email = confirm_token(token)
    except:
        flash('Invalid Token')
        return redirect(url_for('tasks.index'))

    #En este punto el token es valido
    user = User.query.filter_by(email=email).first()

    user.email_confirmed = datetime.now()
    operations.update(user)
    session['user'] = user.serialize
    
    flash('User confirmed', 'success')
    return redirect(url_for('tasks.index'))


@authRoute.route('/logout')
@login_required
def logout():
    # Función de Flask-Login: elimina el usuario de la sesión.
    logout_user()
    return redirect(url_for('auth.login'))


#JWT
@authRoute.route('/user/api', methods=['POST'])
def api():
    # Esta ruta es una API independiente del login HTML.
    # Espera JSON y devuelve un token JWT si las credenciales son correctas.
    if not request.is_json:
        return jsonify({'msj': 'Missing JSN in request'}), 400
    
    username = request.json.get('username', None)
    password = request.json.get('password', None)

    if not username:
        return jsonify({'msj': 'Username not exist'}), 400

    if not password:
        return jsonify({'msj': 'Password not exist'}), 400

    # `authenticate` es una función propia que busca y valida el usuario.
    user = authenticate(username, password)

    if not user:
        return jsonify({'msj': 'Username or password not correct'}), 400

    # Función de Flask-JWT-Extended: genera el token para futuras peticiones.
    access_token = create_access_token(identity=str(user.id))
    return jsonify(access_token=access_token), 200

@authRoute.route('/user/profile')
def profile():
    return render_template('user/profile.html')

@authRoute.route('/user/profile_edit', methods=['GET', 'POST'])
@login_required
def profile_edit():
    form = ChangeInformation()

    formAddress = ChangeAddress()

    formPassword = ChangePasswordForm()

    #Cambio de idioma
    langform = LangForm()

    if request.method == 'GET':
        form.name.data = current_user.first_name
        form.lastname.data = current_user.last_name
        form.email.data = current_user.email
        formPassword.username.data = current_user.username
        if current_user.address is None:
            formAddress.address.data = ''
        else:
            formAddress.address.data = current_user.address.address

        langform.lang.data = current_user.lang.name if current_user.lang else 'EN'

    if form.validate_on_submit() and formPassword.validate_on_submit() and formAddress.validate_on_submit():
        email = form.email.data.strip()
        existing_user = User.query.filter(
            User.email == email,
            User.id != current_user.id,
        ).first()
        if existing_user:
            form.email.errors.append(gettext('This email address is already in use.'))
        else:
            avatar_file = form.avatar.data
            if avatar_file and avatar_file.filename:
                safe_filename = secure_filename(avatar_file.filename)
                if not safe_filename or not config.allowed_extensions_name(safe_filename):
                    form.avatar.errors.append(gettext('Choose a PNG, JPG or GIF image.'))
                else:
                    extension = safe_filename.rsplit('.', 1)[1].lower()
                    filename = f'{uuid.uuid4().hex}.{extension}'
                    avatar_document = file_operations.createDocument(
                        filename=filename,
                        extension=extension,
                        file=avatar_file,
                    )
                    current_user.avatar = avatar_document

            if not form.avatar.errors:
                operations.update(
                    id=current_user.id,
                    first_name=form.name.data.strip(),
                    last_name=form.lastname.data.strip(),
                    email=email,
                    address=formAddress.address.data.strip(),
                    username=formPassword.username.data.strip(),
                    password=formPassword.password.data.strip() if formPassword.password.data else None
                )
                flash(gettext('Profile updated successfully.'), 'success')
                return redirect(url_for('auth.profile'))


    return render_template('user/profile_edit.html', changeInformation=form, changeAddress=formAddress, changePassword=formPassword, langform=langform)


#-- IDIOMAS
@authRoute.route('/lang', methods=('POST', ))
@login_required
def lang():
    form = LangForm()

    if form.validate_on_submit():
        userAuth = operations.getById(session['user']['id'], True)
        userAuth.lang = LangChoices[form.lang.data]
        operations.update(userAuth)
        flash(gettext('Language updated successfully.'), 'success')
    else:
        flash(gettext('Please select a valid language.'), 'danger')

    return redirect(url_for('auth.profile'))