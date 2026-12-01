from json import JSONDecodeError
from unittest.mock import Mock

import pytest
from playwright.sync_api import APIResponse

from framework.utils.api import parse_json_response


def test_parse_valid_json_response():
    # Arrange
    mock_response = Mock(spec=APIResponse)
    expected_json = {
        "responseCode": 201,
        "message": "User created!"
    }
    mock_response.json.return_value = expected_json

    # Act
    actual_json = parse_json_response(mock_response)

    # Assert
    assert actual_json == expected_json
    mock_response.json.assert_called_once_with()


def test_parse_invalid_json_response():
    #Arrange
    mock_response = Mock(spec=APIResponse)
    mock_response.status = 200
    mock_response.headers = {"content-type": "text/html"}
    mock_response.body.return_value = b""
    original_error = JSONDecodeError("Expecting value", "", 0)
    mock_response.json.side_effect = original_error
    expected_message = (
        "Failed to parse response as JSON. "
        "HTTP status: 200, "
        "Content-Type: text/html, "
        "Body length: 0 bytes"
    )

    #Act
    with pytest.raises(ValueError) as exc_info:
        parse_json_response(mock_response)

    #Arrange
    assert exc_info.value.__cause__ is original_error
    assert str(exc_info.value) == expected_message