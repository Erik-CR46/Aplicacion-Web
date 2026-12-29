import os
from html import escape

import click
from sqlalchemy import inspect
from sqlalchemy.engine import make_url

from app import app, db
from app.auth.models import Roles, User
from app.tasks.models import Brand, Document, Gasoline, Tag, Task


DEMO_USERS = (
    ('admin', 'admin123', 'Admin', 'Demo', 'admin'),
    ('user1', 'user123', 'Usuario', 'Uno', 'user'),
    ('user2', 'user123', 'Usuario', 'Dos', 'user'),
)

DEMO_CARS = (
    ('Corolla Hybrid 2022', 'Toyota', 'Hybrid', 34000, 140, 23900, 'Madrid', ('Hybrid', 'Automatic'), '#1769aa'),
    ('Civic Sport 2021', 'Honda', 'Gasoline', 45000, 182, 21750, 'Valencia', ('Automatic',), '#be4d57'),
    ('Focus Titanium 2020', 'Ford', 'Diesel', 58000, 120, 15400, 'Seville', ('Low mileage',), '#627d32'),
    ('X1 sDrive 2021', 'BMW', 'Gasoline', 42000, 136, 28900, 'Madrid', ('SUV', 'Automatic'), '#7255b7'),
    ('A3 Sportback 2022', 'Audi', 'Diesel', 29000, 150, 31500, 'Barcelona', ('Automatic',), '#383f4d'),
    ('Golf Life 2021', 'Volkswagen', 'Gasoline', 52000, 130, 22600, 'Zaragoza', ('Low mileage',), '#2b8c76'),
    ('Sportage HEV 2023', 'Kia', 'Hybrid', 18000, 230, 33900, 'Bilbao', ('SUV', 'Hybrid'), '#d27a2c'),
    ('Tucson 2022', 'Hyundai', 'Diesel', 39000, 136, 27100, 'Malaga', ('SUV',), '#416d9b'),
    ('Model 3 2022', 'Tesla', 'Electric', 31000, 283, 38900, 'Madrid', ('Electric', 'Automatic'), '#a63f63'),
    ('Captur E-Tech 2023', 'Renault', 'Hybrid', 22000, 145, 25400, 'Valencia', ('Hybrid',), '#c19a2e'),
)


def _require_local_sqlite_database():
    database_url = make_url(app.config['SQLALCHEMY_DATABASE_URI'])
    if database_url.get_backend_name() != 'sqlite' or not database_url.database:
        raise click.ClickException('Demo data can only be added to a local SQLite database.')

    database_path = os.path.realpath(database_url.database)
    instance_path = os.path.realpath(app.instance_path)
    try:
        is_inside_instance = os.path.commonpath([instance_path, database_path]) == instance_path
    except ValueError:
        is_inside_instance = False

    if not is_inside_instance or database_path == instance_path:
        raise click.ClickException(
            'The SQLite database must be a file inside the app instance folder.'
        )


def _get_or_create_named(model, field, value):
    item = model.query.filter_by(**{field: value}).first()
    if item is None:
        item = model(**{field: value})
        db.session.add(item)
        db.session.flush()
    return item


def _demo_car_image(model_name, color):
    safe_name = escape(model_name)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" role="img" aria-label="{safe_name}">
<defs>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#edf5fb"/>
    <stop offset="1" stop-color="#d5e3ed"/>
  </linearGradient>
  <linearGradient id="paint" x2="0" y2="1">
    <stop stop-color="{color}"/>
    <stop offset="1" stop-color="#172a3b"/>
  </linearGradient>
</defs>
<rect width="640" height="360" rx="24" fill="url(#sky)"/>
<circle cx="520" cy="82" r="38" fill="#fff" opacity=".65"/>
<path d="M0 274h640v86H0z" fill="#c4d3dc"/>
<path d="M75 246h41l35-75c11-24 31-38 58-38h148c29 0 49 11 67 36l56 77h37c15 0 26 12 26 27v21H92v-20c0-16 0-28 17-28Z" fill="url(#paint)"/>
<path d="m173 208 21-44c4-9 12-14 23-14h69v58Zm131 0v-58h49c13 0 22 5 30 17l30 41Z" fill="#d9edf7"/>
<path d="M82 246h440c13 0 22 9 22 22v8H77v-8c0-13 2-22 5-22Z" fill="{color}"/>
<circle cx="181" cy="274" r="34" fill="#263747"/>
<circle cx="181" cy="274" r="16" fill="#dce7ee"/>
<circle cx="441" cy="274" r="34" fill="#263747"/>
<circle cx="441" cy="274" r="16" fill="#dce7ee"/>
<path d="M102 238h27m360 0h22" stroke="#f9d56e" stroke-width="9" stroke-linecap="round"/>
<text x="320" y="333" text-anchor="middle" fill="#31495d" font-family="Arial, sans-serif" font-size="18" font-weight="700">{safe_name}</text>
</svg>
'''


def _available_demo_email(username):
    email = f'{username}@demo.invalid'
    suffix = 1
    while User.query.filter_by(email=email).first() is not None:
        email = f'{username}-{suffix}@demo.invalid'
        suffix += 1
    return email


def seed_demo_data():
    _require_local_sqlite_database()

    required_tables = {'users', 'roles', 'coches', 'brands', 'tags', 'gasoline', 'files'}
    existing_tables = set(inspect(db.engine).get_table_names())
    missing_tables = required_tables - existing_tables
    if missing_tables:
        missing = ', '.join(sorted(missing_tables))
        raise click.ClickException(
            f'Database tables are missing ({missing}). Run "flask db upgrade" first.'
        )

    roles = {
        name: _get_or_create_named(Roles, 'name', name)
        for name in ('admin', 'user')
    }

    users = []
    for username, password, first_name, last_name, role_name in DEMO_USERS:
        user = User.query.filter_by(username=username).first()
        if user is None:
            user = User(username=username, password=password)
            user.email = _available_demo_email(username)
            user.first_name = first_name
            user.last_name = last_name
            db.session.add(user)
        user.role_id = roles[role_name].id
        users.append(user)
    db.session.flush()

    brands = {
        name: _get_or_create_named(Brand, 'name', name)
        for name in dict.fromkeys(car[1] for car in DEMO_CARS)
    }
    fuels = {
        name: _get_or_create_named(Gasoline, 'type', name)
        for name in dict.fromkeys(car[2] for car in DEMO_CARS)
    }
    tag_names = dict.fromkeys(tag for car in DEMO_CARS for tag in car[7])
    tags = {
        name: _get_or_create_named(Tag, 'name', name)
        for name in tag_names
    }

    upload_folder = app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    for user in users:
        for index, car in enumerate(DEMO_CARS, start=1):
            model_name, brand_name, fuel_name, km, cv, price, place, car_tags, color = car
            demo_model_name = f'Demo - {model_name}'
            filename = f'demo-{user.username}-car-{index:02d}.svg'
            image_path = os.path.join(upload_folder, filename)
            with open(image_path, 'w', encoding='utf-8') as image_file:
                image_file.write(_demo_car_image(model_name, color))

            document = Document.query.filter_by(filename=filename).first()
            if document is None:
                document = Document(filename=filename, extension='svg')
                db.session.add(document)
                db.session.flush()

            task = Task.query.filter_by(
                user_id=user.id,
                model=demo_model_name,
            ).first()
            if task is None:
                task = Task(
                    model=demo_model_name,
                    brand_id=brands[brand_name].id,
                    km=km,
                    cv=cv,
                    price=price,
                    place=place,
                    gasoline_type_id=fuels[fuel_name].id,
                    user_id=user.id,
                    document_id=document.id,
                )
                db.session.add(task)
            elif task.document_id is None:
                task.document_id = document.id

            for tag_name in car_tags:
                tag = tags[tag_name]
                if tag not in task.tags:
                    task.tags.append(tag)

    db.session.commit()
