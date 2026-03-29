import pytest
from m3u_server import create_app, db

def test_app_starts():
    app = create_app()
    with app.app_context():
        pass
    assert True
