from unittest.mock import Mock

from ui import AppUI
from utilities import DEFAULT_COMMANDS, HANDSHAKE_COMMAND


def make_ui():
    app = AppUI.__new__(AppUI)
    app.logger = Mock()
    app.ws_manager = Mock()
    app.ws_connected = False
    return app


def test_handshake_command_has_required_structure():
    assert HANDSHAKE_COMMAND["name"] == "Handshake"
    assert HANDSHAKE_COMMAND["payload"] == {
        "action": "handshake",
        "client": "tkinter-ui",
        "version": 1,
    }


def test_default_commands_include_handshake_command():
    assert HANDSHAKE_COMMAND in DEFAULT_COMMANDS


def test_valid_handshake_payload_returns_true():
    app = make_ui()

    assert app._is_valid_handshake_payload(HANDSHAKE_COMMAND["payload"]) is True


def test_non_dict_handshake_payload_returns_false_and_logs():
    app = make_ui()

    assert app._is_valid_handshake_payload("invalid") is False
    app.logger.log.assert_called_once_with(
        "Invalid handshake payload: expected a JSON object."
    )


def test_missing_action_field_returns_false_and_logs():
    app = make_ui()

    assert app._is_valid_handshake_payload({"client": "tkinter-ui", "version": 1}) is False
    app.logger.log.assert_called_once_with(
        "Invalid handshake payload: missing fields action"
    )


def test_missing_client_field_returns_false_and_logs():
    app = make_ui()

    assert app._is_valid_handshake_payload({"action": "handshake", "version": 1}) is False
    app.logger.log.assert_called_once_with(
        "Invalid handshake payload: missing fields client"
    )


def test_missing_version_field_returns_false_and_logs():
    app = make_ui()

    assert app._is_valid_handshake_payload({"action": "handshake", "client": "tkinter-ui"}) is False
    app.logger.log.assert_called_once_with(
        "Invalid handshake payload: missing fields version"
    )


def test_connected_status_sends_handshake_when_payload_is_valid():
    app = make_ui()

    app._handle_ws_status_change(True)

    assert app.ws_connected is True
    app.logger.log.assert_called_with("Sending default handshake command.")
    app.ws_manager.send_json.assert_called_once_with(HANDSHAKE_COMMAND["payload"])


def test_connected_status_does_not_send_when_payload_is_invalid():
    app = make_ui()
    app._is_valid_handshake_payload = Mock(return_value=False)

    app._handle_ws_status_change(True)

    assert app.ws_connected is True
    app.ws_manager.send_json.assert_not_called()
    app.logger.log.assert_not_called()


def test_disconnected_status_does_not_send_handshake():
    app = make_ui()

    app._handle_ws_status_change(False)

    assert app.ws_connected is False
    app.ws_manager.send_json.assert_not_called()
    app.logger.log.assert_not_called()
