from uuid import uuid4

from app import db
from app.auth.models import User


def test_register_saves_required_user_fields(app, client):
    username = f'register-{uuid4().hex}'
    duplicate_username = f'register-{uuid4().hex}'
    email = f'{username}@example.com'
    form_data = {
        'username': username,
        'email': email,
        'first_name': 'Test',
        'last_name': 'User',
        'password': 'test-password',
        'confirm_password': 'test-password',
    }

    try:
        page = client.get('/register')
        assert page.status_code == 200
        assert b'name="email"' in page.data
        assert b'name="first_name"' in page.data
        assert b'name="last_name"' in page.data

        response = client.post('/register', data=form_data)
        assert response.status_code == 302

        duplicate_response = client.post(
            '/register',
            data={**form_data, 'username': duplicate_username},
        )
        assert duplicate_response.status_code == 200
        assert b'already registered' in duplicate_response.data

        with app.app_context():
            user = User.query.filter_by(username=username).one()
            assert user.email == email
            assert user.first_name == 'Test'
            assert user.last_name == 'User'
            assert User.query.filter_by(username=duplicate_username).first() is None
    finally:
        with app.app_context():
            User.query.filter(
                User.username.in_([username, duplicate_username])
            ).delete(synchronize_session=False)
            db.session.commit()
