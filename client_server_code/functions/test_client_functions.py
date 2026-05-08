import pytest 
from functions.client_functions import conectar, escuchar_mensajes

# tests for the conectar function:

# ----- test 1 - Connection Success -----
def test_connection_success(mocker):
    mock_socket_class = mocker.patch("functions.client_functions.socket.socket")

    mock_socket_instance = mock_socket_class.return_value

    conection_res = conectar(8000, 'localhost', num_reintentos=1, tiempo_sleep=0)

    assert conection_res == mock_socket_instance
    mock_socket_instance.connect.assert_called_once_with((8000, 'localhost'))



# ----- test 2 - Connection Success after 3 attemps -----
def test_connection_last_success(mocker):
    mock_socket_class = mocker.patch("functions.client_functions.socket.socket")
    mock_time_sleep = mocker.patch("functions.client_functions.time.sleep")

    mock_socket_instance = mock_socket_class.return_value

    # configure the mock_socket_instance to fail two times...
    mock_socket_instance.connect.side_effect = [
        Exception("first fail"),
        Exception("Second Fail"),
        None
    ]

    connection_res = conectar(8000, 'localhost', num_reintentos=3, tiempo_sleep=0)

    # -- Verify that connection is still happening after 3 attempts
    assert connection_res == mock_socket_instance
    assert mock_socket_instance.connect.call_count == 3
    assert mock_time_sleep.call_count == 3



# ----- test 3 - Connection Fail -----
def test_connection_fail(mocker, capsys):
    # seems like this works like something like beautifulsoup in a sense that you iterate the values similary
    mock_socket_instance = mocker.patch("functions.client_functions.socket.socket").return_value
    mock_socket_instance.connect.side_effect = Exception('Error de red')

    # run the function in the background making it fail
    res = conectar(8000, 'localhost', num_reintentos=1, tiempo_sleep=0)
    
    # capture the error in the sys and assert the captured data out
    system_cap = capsys.readouterr()
    assert "[error]" in system_cap.out
    assert "Error de red" in system_cap.out
    # verifie that the response is none and not a socket
    assert res == None


# tests for the function escuchar_mensajes(socket_cliente):

# ---- test 1 - The mesage is recived correcly ----
def test_message_recived_correcly(mocker, capsys):
    mock_socket_instance = mocker.patch('functions.client_functions.socket.socket').return_value

    # create a instance of a socket that sends a decoded message
    mock_socket_instance.recv.side_effect = [b"hola mundo b", b""]

    # execute the function with the created mock 
    escuchar_mensajes(mock_socket_instance)

    captured_res = capsys.readouterr()
    # test if the output is what i expected 
    assert "hola mundo" in captured_res.out


# ----- test 2 - There is an error in the client socket -----
def test_broke_socket_client(mocker, capsys):
    mock_socket_instance = mocker.patch('functions.client_functions.socket.socket').return_value

    mock_socket_instance.recv.side_effect = Exception()

    escuchar_mensajes(mock_socket_instance)

    captured_res = capsys.readouterr()
    assert "[error] : [No conexion to server]" in captured_res.out