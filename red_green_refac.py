# ---- whanted to do at least one more function with TDD -----
# modules
import pytest
import socket
import threading
from client_server_code.functions.server_functions import client_management

lock = threading.Lock()

# --- function that lest the server write commands in terminal while listening and broadcasting ---
# function 1 : accepts incoming clients
def server_accept_loop(server_sock, clients):
    # [ green ] : test 1 - the server now listen to incoming clients
    while True:
        try:
            client_socket, direction = server_sock.accept()
            with lock:
                clients.append(client_socket)
            
            hilo = threading.Thread(
                target=client_management,
                args=(client_socket, direction, clients),
                daemon=True
            )
            hilo.start()
        except Exception as e:
            print(f"[error] : {e}")
            break

# function 2 : if input /salir -> server.close()
def server_loop(server_sock):
    # [ green ] : now there is a loop that listen to incoming clients and have an option to close the server

    clients = []

    hilo = threading.Thread(
        target=server_accept_loop,
        args=(server_sock, clients),
        daemon=True
    )

    hilo.start()
    
    while True:
        opcion = input("/salir para salir del bucle")
        if opcion.strip() == "/salir":
            break

    server_sock.close()

# funcion 3 : 

# ---- test 1 - the server accept coming clients ----
def test_server_accept_loop(mocker):
    # this are the data for the mock client
    mock_conn = mocker.MagicMock()
    mock_addrs = ("127.0.0.1", 9999)
    mock_client_list = []
    
    # mock server data and thread
    mock_threading = mocker.patch('red_green_refac.threading')
    mock_server_socket = mocker.patch('red_green_refac.socket.socket')


    mock_server_socket.accept.side_effect = [(mock_conn, mock_addrs), Exception("error")]

    
    server_accept_loop(mock_server_socket, mock_client_list)

    assert mock_server_socket.accept.call_count == 2
    assert mock_conn in mock_client_list

    mock_threading.Thread.assert_called_once_with(
        target=client_management, 
        args=(mock_conn, mock_addrs, mock_client_list), 
        daemon=True)

    mock_threading.Thread.return_value.start.assert_called_once()


# ----- test 2 - Server create an hilo for the input salir -----
def test_server_loop_salir(mocker):
    mock_server_socket = mocker.patch("red_green_refac.socket.socket")

    mock_threading = mocker.patch("red_green_refac.threading")
    mocker.patch('builtins.input', return_value='/salir')

    server_loop(mock_server_socket)

    actual_args = mock_threading.Thread.call_args.kwargs['args']
    actual_client_list = actual_args[1]

    mock_threading.Thread.assert_called_once_with(
        target=server_accept_loop,
        args=(mock_server_socket, actual_client_list),
        daemon=True)
    
    mock_threading.Thread.return_value.start.assert_called_once()
    mock_server_socket.close.assert_called_once()


# ----- test 3 - Server is not close if input != /salir and spaces-----
def test_server_loop_not_salir(mocker):
    mock_server_socket = mocker.patch("red_green_refac.socket.socket")

    mock_threading = mocker.patch("red_green_refac.threading")
    mocker.patch('builtins.input', side_effect=['hola', 'no funciona', ' /salir '])

    server_loop(mock_server_socket)

    actual_args = mock_threading.Thread.call_args.kwargs['args']
    actual_client_list = actual_args[1]

    mock_threading.Thread.assert_called_once_with(
        target=server_accept_loop,
        args=(mock_server_socket, actual_client_list),
        daemon=True)
    
    mock_threading.Thread.return_value.start.assert_called_once()
    mock_server_socket.close.assert_called_once()    