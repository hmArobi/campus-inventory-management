
from unittest.mock import Mock

from app.db import get_db_connection
import app.db


def test_get_db_connection_uses_environment_variables(monkeypatch):
    # Arrange: provide test database settings
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "3306")
    monkeypatch.setenv("DB_USER", "test_user")
    monkeypatch.setenv("DB_PASSWORD", "test_password")
    monkeypatch.setenv("DB_NAME", "test_database")

    mock_connection = Mock()

    # Replace the real database connector with a mock
    mock_connect = Mock(return_value=mock_connection)
    monkeypatch.setattr(app.db.pymysql, "connect", mock_connect)

    # Act
    result = get_db_connection()

    # Assert
    assert result is mock_connection

    mock_connect.assert_called_once_with(
        host="localhost",
        port=3306,
        user="test_user",
        password="test_password",
        database="test_database",
        cursorclass=app.db.pymysql.cursors.DictCursor,
        autocommit=False
    )
