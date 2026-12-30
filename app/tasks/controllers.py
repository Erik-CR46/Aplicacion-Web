from flask import Blueprint, render_template, request, redirect, session, url_for, flash, abort, send_from_directory, jsonify
from sqlalchemy import func, or_
from flask_login import login_required, current_user
from flask_babel import gettext
from app.tasks import operations, forms, models as task_models
from werkzeug.utils import secure_filename
from app import app, config, db
from app.auth import models as auth_models
from app.util.decorators import admin_required
from app.util.confirmation import generate_confirmation_token, confirm_token
import os


taskRoute = Blueprint('tasks', __name__, url_prefix='/tasks')


def can_manage_task(task):
    is_admin = current_user.role is not None and current_user.role.name == 'admin'
    return task.user_id == current_user.id or is_admin


@taskRoute.before_request
@login_required
def before():
    pass


@taskRoute.route('/')
@login_required
def index():
    #print(generate_confirmation_token("a@gmail.com"))
    #print(confirm_token("ImFAZ21haWwuY29tIg.azOkrg.lxmXcNtRNMs9L2G6gKo7SZEVl-A"))
    #token = generate_confirmation_token(current_user.email)
    #print(token)
    task_list = operations.pagination(
        page=request.args.get('page', 1, type=int),
        user_id=current_user.id,
    )
    return render_template(
        "dashboard/tasks/index.html",
        task_list=task_list,
        catalog_page=False,
    )


@taskRoute.route('/catalog')
@login_required
def catalog():
    task_list = operations.pagination(page=request.args.get('page', 1, type=int))
    return render_template(
        "dashboard/tasks/index.html",
        task_list=task_list,
        catalog_page=True,
    )

@taskRoute.route('/catalog/search')
def catalog_search():
    search_text = request.args.get('q', '').strip()
    place = request.args.get('place', '').strip()
    raw_brand_id = request.args.get('brand_id', '').strip()
    raw_min_price = request.args.get('min_price', '').strip()
    raw_max_price = request.args.get('max_price', '').strip()
    raw_page = request.args.get('page', '1')

    try:
        brand_id = int(raw_brand_id) if raw_brand_id else None
        min_price = int(raw_min_price) if raw_min_price else None
        max_price = int(raw_max_price) if raw_max_price else None
        page = int(raw_page)
    except ValueError:
        return jsonify(error='Los filtros deben contener valores válidos.'), 400

    if page < 1 or (min_price is not None and min_price < 0):
        return jsonify(error='El precio o la página no son válidos.'), 400

    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        return jsonify(error='El precio mínimo no puede superar al máximo.'), 400

    query = task_models.Task.query

    if search_text:
        pattern = f'%{search_text}%'
        query = query.filter(
            or_(
                task_models.Task.model.ilike(pattern),
                task_models.Task.brand.has(
                    task_models.Brand.name.ilike(pattern)
                ),
            )
        )

    if place:
        query = query.filter(task_models.Task.place == place)

    if brand_id is not None:
        query = query.filter(task_models.Task.brand_id == brand_id)

    if min_price is not None:
        query = query.filter(task_models.Task.price >= min_price)

    if max_price is not None:
        query = query.filter(task_models.Task.price <= max_price)

    results = query.order_by(task_models.Task.id).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )

    places = (
        db.session.query(task_models.Task.place)
        .filter(
            task_models.Task.place.isnot(None),
            task_models.Task.place != '',
        )
        .distinct()
        .order_by(task_models.Task.place)
        .all()
    )

    maximum_price = (
        db.session.query(func.max(task_models.Task.price)).scalar() or 0
    )

    return jsonify({
        'items': [
            {
                'id': vehicle.id,
                'model': vehicle.model,
                'brand': vehicle.brand.name if vehicle.brand else None,
                'price': vehicle.price,
                'place': vehicle.place,
                'image_url': (
                    url_for('tasks.document', id=vehicle.document.id)
                    if vehicle.document and vehicle.document.filename
                    else None
                ),
                'edit_url': (
                    url_for('tasks.update', id=vehicle.id)
                    if can_manage_task(vehicle)
                    else None
                ),
                'delete_url': (
                    url_for('tasks.delete', id=vehicle.id)
                    if can_manage_task(vehicle)
                    else None
                ),
            }
            for vehicle in results.items
        ],
        'options': {
            'brands': [
                {'id': brand.id, 'name': brand.name}
                for brand in task_models.Brand.query.order_by(
                    task_models.Brand.name
                ).all()
            ],
            'places': [place_row[0] for place_row in places],
        },
        'price_bounds': {
            'min': 0,
            'max': maximum_price,
        },
        'pagination': {
            'page': results.page,
            'pages': results.pages,
            'total': results.total,
        },
    })

@taskRoute.route('/document/<int:id>')
@login_required
def document(id:int):
    document = operations.getByIdDocument(id, show404=False)
    if document is None:
        abort(404)

    upload_dir = os.path.join(app.instance_path, app.config['UPLOAD_FOLDER'])
    return send_from_directory(upload_dir, document.filename)


@taskRoute.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    form = forms.Task()
    form.brand.choices = operations.getBrandChoices()
    form.gasoline.choices = operations.getTypeGasoline()

    if form.validate_on_submit():
        operations.create(
            name=form.model.data,
            brand_id=form.brand.data,
            km=form.km.data,
            cv=form.cv.data,
            price=form.price.data,
            place=form.place.data,
            gasoline_type_id=form.gasoline.data,
        )

        flash(gettext("Vehicle created successfully."), "success")
        return redirect(url_for('tasks.index'))
    return render_template("dashboard/tasks/create.html", form=form)

@taskRoute.route('/delete/<int:id>')
def delete(id:int):
    task = operations.getById(id, show404=True)
    if not can_manage_task(task):
        abort(403)
    operations.deleteDocument(id)
    operations.delete(id)
    flash(gettext('Vehicle deleted successfully.'), 'success')
    return redirect(url_for('tasks.index'))

@taskRoute.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id:int):
    task = operations.getById(id, show404=True)
    if not can_manage_task(task):
        abort(403)
    form = forms.Task()
    form.brand.choices = [(brand.id, brand.name) for brand in task_models.Brand.query.all()]
    form.gasoline.choices = [(gas.id, gas.type) for gas in task_models.Gasoline.query.all()]

    #tags
    form_tag = forms.TaskTagAdd()
    form_tag.tag.choices = [(tag.id, tag.name) for tag in task_models.Tag.query.all()]

    formTagRemove = forms.TaskTagRemove()

    document = None

    if task.document_id is not None:
        document = operations.getByIdDocument(task.document_id)

    if request.method == 'GET':
        form.model.data = task.model
        form.brand.data = task.brand_id
        form.km.data = task.km
        form.cv.data = task.cv
        form.price.data = task.price
        form.place.data = task.place
        form.gasoline.data = task.gasoline_type_id

    if form.validate_on_submit():
        operations.update(
            id,
            form.model.data,
            form.brand.data,
            gasoline_type_id=form.gasoline.data,
        )

        if form.file.data and config.allowed_extensions_name(form.file.data.filename):
            taskdb_file = form.file.data
            filename = secure_filename(taskdb_file.filename)
            document = operations.createDocument(filename=filename, extension=filename.split('.')[-1], file=taskdb_file)
            operations.update(
                id,
                form.model.data,
                form.brand.data,
                document_id=document.id,
                gasoline_type_id=form.gasoline.data,
            )

        flash(gettext('Vehicle updated successfully.'), 'success')

        return redirect(url_for('tasks.index'))


    return render_template("dashboard/tasks/update.html", form=form, formTag=form_tag, formTagRemove=formTagRemove, id=id, document=document, task=task)

#tag

@taskRoute.route('/<int:id>/tag/add', methods=['POST'])
def add_tag(id:int):
    task = operations.getById(id, show404=True)
    if not can_manage_task(task):
        abort(403)

    formTag = forms.TaskTagAdd()
    formTag.tag.choices = [(tag.id, tag.name) for tag in task_models.Tag.query.all()]

    if formTag.validate_on_submit():
        operations.addTag(id, formTag.tag.data)

    #flash('Tag added successfully!', 'success')
    return redirect(url_for('tasks.update', id=id))

@taskRoute.route('/<int:id>/tag/remove', methods=['POST'])
def remove_tag(id:int):
    task = operations.getById(id, show404=True)
    if not can_manage_task(task):
        abort(403)

    formTagRemove = forms.TaskTagRemove()

    if formTagRemove.validate_on_submit():
        operations.removeTag(id, formTagRemove.tag.data)

    return redirect(url_for('tasks.update', id=id))

@taskRoute.route('/admin_panel')
@admin_required
def admin_panel():
    brands = task_models.Brand.query.order_by(task_models.Brand.name).all()
    tags = task_models.Tag.query.order_by(task_models.Tag.name).all()
    gasoline_types = task_models.Gasoline.query.order_by(task_models.Gasoline.type).all()
    counts = {
        'users': auth_models.User.query.count(),
        'vehicles': task_models.Task.query.count(),
        'brands': len(brands),
        'tags': len(tags),
        'gasoline_types': len(gasoline_types),
    }

    return render_template(
        'dashboard/admin_panel.html',
        brand_form=forms.BrandForm(),
        tag_form=forms.TagForm(),
        gasoline_form=forms.GasolineForm(),
        delete_form=forms.DeleteForm(),
        brands=brands,
        tags=tags,
        gasoline_types=gasoline_types,
        counts=counts,
    )


def _submit_admin_name_form(form_class, add_operation, success_message):
    form = form_class()
    if not form.validate_on_submit():
        flash(gettext('Please enter a valid name.'), 'warning')
        return redirect(url_for('tasks.admin_panel'))

    try:
        add_operation(form.name.data)
    except ValueError as error:
        flash(gettext(str(error)), 'warning')
    else:
        flash(gettext(success_message), 'success')

    return redirect(url_for('tasks.admin_panel'))


@taskRoute.route('/admin_panel/brands', methods=['POST'])
@admin_required
def admin_add_brand():
    return _submit_admin_name_form(
        forms.BrandForm,
        operations.add_brandDB,
        'Brand added successfully.',
    )


@taskRoute.route('/admin_panel/tags', methods=['POST'])
@admin_required
def admin_add_tag():
    return _submit_admin_name_form(
        forms.TagForm,
        operations.add_tagDB,
        'Tag added successfully.',
    )


@taskRoute.route('/admin_panel/gasoline-types', methods=['POST'])
@admin_required
def admin_add_gasoline_type():
    return _submit_admin_name_form(
        forms.GasolineForm,
        operations.add_gasolineDB,
        'Fuel type added successfully.',
    )


def _delete_admin_item(delete_operation, item_id, success_message, in_use_message):
    form = forms.DeleteForm()
    if not form.validate_on_submit():
        flash(gettext('Invalid delete request.'), 'warning')
        return redirect(url_for('tasks.admin_panel'))

    if delete_operation(item_id):
        flash(gettext(success_message), 'success')
    else:
        flash(gettext(in_use_message), 'warning')
    return redirect(url_for('tasks.admin_panel'))


@taskRoute.route('/admin_panel/brands/<int:item_id>/delete', methods=['POST'])
@admin_required
def admin_delete_brand(item_id):
    return _delete_admin_item(
        operations.delete_brandDB,
        item_id,
        'Brand deleted successfully.',
        'This brand is assigned to vehicles and cannot be deleted.',
    )


@taskRoute.route('/admin_panel/tags/<int:item_id>/delete', methods=['POST'])
@admin_required
def admin_delete_tag(item_id):
    return _delete_admin_item(
        operations.delete_tagDB,
        item_id,
        'Tag deleted successfully.',
        'This tag is assigned to vehicles and cannot be deleted.',
    )


@taskRoute.route('/admin_panel/gasoline-types/<int:item_id>/delete', methods=['POST'])
@admin_required
def admin_delete_gasoline_type(item_id):
    return _delete_admin_item(
        operations.delete_gasolineDB,
        item_id,
        'Fuel type deleted successfully.',
        'This fuel type is assigned to vehicles and cannot be deleted.',
    )