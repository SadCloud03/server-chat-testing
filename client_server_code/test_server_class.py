# test_server_class.py
import pytest
from server_class import Server


# tests for Create_server

# ----- test 1 - Server socket is created and starts listening -----
def test_create_server_success(mocker, capsys):
    mock_socket_class = mocker.patch("server_class.socket.socket")
    mock_socket_instance = mock_socket_class.return_value

    s = Server("localhost", 8000)
    s.Create_server()

    mock_socket_instance.bind.assert_called_once_with(("localhost", 8000))
    mock_socket_instance.listen.assert_called_once()
    assert s.server_socket == mock_socket_instance

    captured = capsys.readouterr()
    assert "listening in" in captured.out


# tests for Server_loop


# ----- test 1 - Accepts a client, sends success, appends to list, starts thread -----
def test_server_loop_accepts_client(mocker):
    mocker.patch("server_class.threading.Thread")
    mocker.patch("server_class.client_management")

    mock_client_socket = mocker.MagicMock()
    mock_direction = ("127.0.0.1", 9999)

    s = Server("localhost", 8000)
    s.server_socket = mocker.MagicMock()

    # first accept() returns a client, second raises to break the loop
    s.server_socket.accept.side_effect = [
        (mock_client_socket, mock_direction),
        Exception("stop loop")
    ]

    with pytest.raises(Exception, match="stop loop"):
        s.Server_loop()

    mock_client_socket.send.assert_called_once_with("[conection] : success".encode())
    assert mock_client_socket in s.clients


# ----- test 2 - Thread is started for each connected client -----
def test_server_loop_starts_thread_per_client(mocker):
    mock_thread_class = mocker.patch("server_class.threading.Thread")
    mock_thread_instance = mock_thread_class.return_value
    mocker.patch("server_class.client_management")

    mock_client_socket = mocker.MagicMock()

    s = Server("localhost", 8000)
    s.server_socket = mocker.MagicMock()

    s.server_socket.accept.side_effect = [
        (mock_client_socket, ("127.0.0.1", 9999)),
        Exception("stop loop")
    ]

    with pytest.raises(Exception, match="stop loop"):
        s.Server_loop()

    mock_thread_class.assert_called_once_with(
        target=mocker.ANY,
        args=(mock_client_socket, ("127.0.0.1", 9999), s.clients),
        daemon=True
    )
    mock_thread_instance.start.assert_called_once()


# ----- test 3 - Multiple clients are all appended to the list -----
def test_server_loop_multiple_clients(mocker):
    mocker.patch("server_class.threading.Thread")
    mocker.patch("server_class.client_management")

    client_a = mocker.MagicMock()
    client_b = mocker.MagicMock()

    s = Server("localhost", 8000)
    s.server_socket = mocker.MagicMock()

    s.server_socket.accept.side_effect = [
        (client_a, ("127.0.0.1", 9001)),
        (client_b, ("127.0.0.1", 9002)),
        Exception("stop loop")
    ]

    with pytest.raises(Exception, match="stop loop"):
        s.Server_loop()

    assert client_a in s.clients
    assert client_b in s.clients
    assert len(s.clients) == 2