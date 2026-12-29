import os
from sqlalchemy.orm import session
from app.tasks import models
from app import app, db, config, cache
from flask_login import current_user


def getById(id: int, show404=False):
    if show404:
        task = db.get_or_404(models.Task, id)
    else:
        task = db.session.get(models.Task, id)
    return task

def getAll():
    tasks = db.session.query(models.Task).all()
    return tasks

@cache.memoize(timeout=300)
def getBrandChoices():
    return [(brand.id, brand.name) for brand in models.Brand.query.all()]

@cache.memoize(timeout=300)
def getTypeGasoline():
    return [(gas.id, gas.type) for gas in models.Gasoline.query.all()]


def create(name:str, price:int=0, gasoline_type_id:int=None, brand_id:int=None, km:int=0, cv:int=0, place:str=None):
    taskdb = models.Task(
        model=name,
        brand_id=brand_id,
        km=km,
        cv=cv,
        price=price,
        place=place,
        gasoline_type_id=gasoline_type_id,
        user_id = current_user.id
    )
    db.session.add(taskdb)
    db.session.commit()
    db.session.refresh(taskdb)
    return taskdb

def update(id:int, name:str, brand_id:int=None, document_id:int=None, gasoline_type_id:int=None):
    taskdb = getById(id=id, show404=True)

    taskdb.model = name
    taskdb.brand_id = brand_id

    if gasoline_type_id is not None:
        taskdb.gasoline_type_id = gasoline_type_id

    if document_id is not None:
        taskdb.document_id = document_id

    db.session.add(taskdb)

    db.session.commit()
    db.session.refresh(taskdb)
    return taskdb

def delete(id:int):
    taskdb = getById(id=id, show404=True)
    db.session.delete(taskdb)
    db.session.commit()

def pagination(page:int=1, per_page:int=10, user_id=None):
    query = models.Task.query
    if user_id is not None:
        query = query.filter_by(user_id=user_id)
    return query.paginate(page=page, per_page=per_page)


def createDocument(filename:str, extension:str, file=None):
    taskdb = models.Document(filename=filename, extension=extension)
    db.session.add(taskdb)
    db.session.commit()
    db.session.refresh(taskdb)

    if file is not None:
        file.save(os.path.join(app.instance_path, app.config['UPLOAD_FOLDER'], filename))

    return taskdb



def getByIdDocument(id: int, show404=False):
    if show404:
        task = db.get_or_404(models.Document, id)
    else:
        task = db.session.get(models.Document, id)
    return task

def deleteDocument(id:int):
    taskdb = getById(id=id, show404=False)
    document_id = id

    if taskdb is not None and taskdb.document_id is not None:
        document_id = taskdb.document_id

    document = getByIdDocument(id=document_id, show404=False)

    if document is not None:
        file_path = os.path.join(app.instance_path, app.config['UPLOAD_FOLDER'], document.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        db.session.delete(document)

    if taskdb is not None:
        taskdb.document_id = None
        db.session.add(taskdb)

    db.session.commit()

#tags

def addTag(id:int, tag_id:int):
    task = getById(id=id)
    tag = models.Tag.query.get_or_404(tag_id)
    task.tags.append(tag)


    db.session.add(task)
    db.session.commit()
    db.session.refresh(task)

    return task

def removeTag(id:int, tag_id:int):
    task = getById(id=id)
    tag = models.Tag.query.get_or_404(tag_id)
    task.tags.remove(tag)

    db.session.add(task)
    db.session.commit()
    db.session.refresh(task)

    return task


def last_task():
    task = models.Task.query.order_by(models.Task.id.desc()).first()
    return task.id


def add_brandDB(name:str):
    name = name.strip()
    if not name:
        raise ValueError('Brand name cannot be empty.')
    if models.Brand.query.filter_by(name=name).first():
        raise ValueError('That brand already exists.')

    brand = models.Brand(name=name)
    db.session.add(brand)
    db.session.commit()
    db.session.refresh(brand)
    return brand


def delete_brandDB(brand_id: int):
    brand = db.get_or_404(models.Brand, brand_id)
    if models.Task.query.filter_by(brand_id=brand_id).first():
        return False

    db.session.delete(brand)
    db.session.commit()
    return True


def add_tagDB(name: str):
    name = name.strip()
    if not name:
        raise ValueError('Tag name cannot be empty.')
    if models.Tag.query.filter_by(name=name).first():
        raise ValueError('That tag already exists.')

    tag = models.Tag(name=name)
    db.session.add(tag)
    db.session.commit()
    db.session.refresh(tag)
    return tag


def delete_tagDB(tag_id: int):
    tag = db.get_or_404(models.Tag, tag_id)
    task_usage = db.session.query(models.task_tags.c.task_id).filter(
        models.task_tags.c.tag_id == tag_id
    ).first()
    if task_usage:
        return False

    db.session.delete(tag)
    db.session.commit()
    return True


def add_gasolineDB(name: str):
    name = name.strip()
    if not name:
        raise ValueError('Fuel type cannot be empty.')
    if models.Gasoline.query.filter_by(type=name).first():
        raise ValueError('That fuel type already exists.')

    gasoline = models.Gasoline(type=name)
    db.session.add(gasoline)
    db.session.commit()
    db.session.refresh(gasoline)
    return gasoline


def delete_gasolineDB(gasoline_id: int):
    gasoline = db.get_or_404(models.Gasoline, gasoline_id)
    if models.Task.query.filter_by(gasoline_type_id=gasoline_id).first():
        return False

    db.session.delete(gasoline)
    db.session.commit()
    return True