import pytest
from functions.server_functions import do_broadcast, client_management


# tests for the do_broadcast function

# ----- test 1 - Message is sent to all clients except sender -----
def test_broadcast_skips_sender(mocker):
    sender = mocker.MagicMock() #Discover that this literaly saves me a lot of time :(
    client_a = mocker.MagicMock()
    client_b = mocker.MagicMock()

    clients = [sender, client_a, client_b]

    do_broadcast(sender, b"hello", clients)

    # sender should NOT receive the message
    sender.send.assert_not_called()

    # other clients should receive it
    client_a.send.assert_called_once_with(b"hello")
    client_b.send.assert_called_once_with(b"hello")


# ----- test 2 - Broken client is removed from the list -----
def test_broadcast_removes_broken_client(mocker):
    sender = mocker.MagicMock()
    broken_client = mocker.MagicMock()
    good_client = mocker.MagicMock()

    broken_client.send.side_effect = Exception("broken pipe")

    #silent skipping of the good_client was happening in the background
    clients = [sender, broken_client, good_client]

    do_broadcast(sender, b"hello", clients)

    # broken client should be removed
    assert broken_client not in clients

    # good client should still be there and have received the message
    assert good_client in clients
    good_client.send.assert_called_once_with(b"hello")


# ----- test 3 - No clients besides sender, nothing happens -----
def test_broadcast_no_other_clients(mocker):
    sender = mocker.MagicMock()
    clients = [sender]

    # should not raise, sender just gets skipped
    do_broadcast(sender, b"hello", clients)

    sender.send.assert_not_called()



# tests for the client_management function

# ----- test 1 - Message received and broadcasted correctly -----
def test_client_management_broadcasts_message(mocker, capsys):
    mock_socket = mocker.MagicMock()
    mock_broadcast = mocker.patch("functions.server_functions.do_broadcast")

    # send one message then an empty bytes to break the loop
    mock_socket.recv.side_effect = [b"hola mundo", b""]

    clients = [mock_socket]

    client_management(mock_socket, "127.0.0.1:9999", clients)

    captured = capsys.readouterr()

    # the message should have been printed
    assert "hola mundo" in captured.out

    # broadcast should have been called with the message
    mock_broadcast.assert_called_once_with(mock_socket, b"hola mundo", clients)


# ----- test 2 - Client is removed on disconnect -----
def test_client_management_removes_client_on_disconnect(mocker, capsys):
    mock_socket = mocker.MagicMock()
    mocker.patch("functions.server_functions.do_broadcast")

    mock_socket.recv.side_effect = [b""]

    clients = [mock_socket]

    client_management(mock_socket, "127.0.0.1:9999", clients)

    # client should be removed after empty message
    assert mock_socket not in clients
    mock_socket.close.assert_called_once()


# ----- test 3 - Socket exception causes clean disconnect -----
def test_client_management_handles_socket_exception(mocker, capsys):
    mock_socket = mocker.MagicMock()
    mocker.patch("functions.server_functions.do_broadcast")

    mock_socket.recv.side_effect = Exception("connection reset")

    clients = [mock_socket]

    client_management(mock_socket, "127.0.0.1:9999", clients)

    captured = capsys.readouterr()

    # client should still be cleaned up on exception
    assert mock_socket not in clients
    mock_socket.close.assert_called_once()

    # disconnect message should be printed
    assert "desconection" in captured.out


# ----- test 4 - Connection and disconnection are logged -----
def test_client_management_logs_connection_info(mocker, capsys):
    mock_socket = mocker.MagicMock()
    mocker.patch("functions.server_functions.do_broadcast")

    mock_socket.recv.side_effect = [b""]

    clients = [mock_socket]
    direction = "192.168.1.5:4321"

    client_management(mock_socket, direction, clients)

    captured = capsys.readouterr()

    assert direction in captured.out