import pytest
from client_class import client


# tests for Crear_cliente


# ----- test 1 - Client is created and connection message is sent -----
def test_crear_cliente_success(mocker):
    mock_conectar = mocker.patch("client_class.conectar")
    mock_socket = mock_conectar.return_value

    # mock input() to return a name
    mocker.patch("builtins.input", return_value="Ivan")

    c = client("localhost", 8000)
    c.Crear_cliente()

    assert c.nombre_cliente == "Ivan"
    assert c.socket_cliente == mock_socket
    mock_socket.send.assert_called_once_with("[conectando] : Ivan".encode())


# ----- test 2 - Empty name defaults to "Desconocido" -----
def test_crear_cliente_empty_name_defaults(mocker):
    mock_conectar = mocker.patch("client_class.conectar")
    mocker.patch("builtins.input", return_value="")

    c = client("localhost", 8000)
    c.Crear_cliente()

    assert c.nombre_cliente == "Desconocido"


# ----- test 3 - Send fails and error is printed -----
def test_crear_cliente_send_fails(mocker, capsys):
    mock_conectar = mocker.patch("client_class.conectar")
    mock_socket = mock_conectar.return_value
    mock_socket.send.side_effect = Exception("send failed")

    mocker.patch("builtins.input", return_value="Ivan")

    c = client("localhost", 8000)
    c.Crear_cliente()

    captured = capsys.readouterr()
    assert "[error]" in captured.out
    assert "send failed" in captured.out


# tests for Bucle_cliente_servidor


# ----- test 1 - "./salir" sends disconnect message and breaks loop -----
def test_bucle_salir_command(mocker):
    mock_conectar = mocker.patch("client_class.conectar")
    mock_socket = mock_conectar.return_value

    # mock the listener thread so it does nothing
    mocker.patch("client_class.threading.Thread")

    # input() returns "./salir" to exit the loop
    mocker.patch("builtins.input", return_value="./salir")

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    mock_socket.send.assert_called_once_with("[Ivan] : [desconection]".encode())
    mock_socket.close.assert_called()



# ----- test 2 - "./reconnect" calls conectar again -----
def test_bucle_reconnect_command(mocker):
    mock_conectar = mocker.patch("client_class.conectar")
    mock_socket = mock_conectar.return_value
    mocker.patch("client_class.threading.Thread")

    # first input reconnects, second exits
    mocker.patch("builtins.input", side_effect=["./reconnect", "./salir"])

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    # conectar should have been called once for the reconnect
    mock_conectar.assert_called_once_with(8000, "localhost")



# ----- test 3 - "./help" prints instructions and continues -----
def test_bucle_help_command(mocker, capsys):
    mocker.patch("client_class.conectar")
    mock_socket = mocker.MagicMock()
    mocker.patch("client_class.threading.Thread")

    mocker.patch("builtins.input", side_effect=["./help", "./salir"])

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    captured = capsys.readouterr()
    assert "./salir" in captured.out
    assert "./reconnect" in captured.out



# ----- test 4 - Normal message is sent correctly -----
def test_bucle_sends_normal_message(mocker):
    mocker.patch("client_class.conectar")
    mock_socket = mocker.MagicMock()
    mocker.patch("client_class.threading.Thread")

    mocker.patch("builtins.input", side_effect=["hello there", "./salir"])

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    # check the normal message was sent (first send call)
    expected = "[Ivan] : [message] : hello there".encode()
    mock_socket.send.assert_any_call(expected)



# ----- test 5 - Exception triggers exit prompt, user chooses to leave -----
def test_bucle_exception_user_exits(mocker, capsys):
    mocker.patch("client_class.conectar")
    mock_socket = mocker.MagicMock()
    mocker.patch("client_class.threading.Thread")

    mock_socket.send.side_effect = Exception("network error")

    # first input() triggers the send exception
    # second input() is the "desea salir" prompt — user says "s"
    mocker.patch("builtins.input", side_effect=["hello", "s"])

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    captured = capsys.readouterr()
    assert "[error]" in captured.out
    assert "[closed client]" in captured.out



# ----- test 6 - Exception triggers exit prompt, user chooses to stay -----
def test_bucle_exception_user_stays(mocker):
    mocker.patch("client_class.conectar")
    mock_socket = mocker.MagicMock()
    mocker.patch("client_class.threading.Thread")

    # fail once, then recover and exit normally
    mock_socket.send.side_effect = [Exception("blip"), None, None]

    mocker.patch("builtins.input", side_effect=["hello", "n", "./salir"])

    c = client("localhost", 8000)
    c.socket_cliente = mock_socket
    c.nombre_cliente = "Ivan"

    c.Bucle_cliente_servidor()

    # loop continued after choosing "n", then exited on "./salir"
    mock_socket.close.assert_called()