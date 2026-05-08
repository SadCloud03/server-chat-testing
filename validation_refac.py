# ---- refactor of funcions created at red_green_refac.py and integration testing 

# ---- whanted to do at least one more function with TDD -----
# modules
import pytest
import socket
import threading
from client_server_code.functions.server_functions import client_management

lock = threading.Lock()

# [GREEN] : function 1 : the server now listen to incoming clients 

def server_accept_loop(server_sock, clients):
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

# [GREEN] : function 2 : now there is a loop that listen to incoming clients and have an option to close the server

def server_loop(server_sock):
    clients = []

    hilo = threading.Thread(
        target=server_accept_loop,
        args=(server_sock, clients),
        daemon=True
    )

    hilo.start()
    
    while True:
        try:
            opcion = input("[/salir] : para salir del bucle\n") #now this is more clear
            if opcion.strip() == "/salir":
                print('[Closing server]')
                break
            print('[Not a command] : ', opcion) #at least see what happend
        except KeyboardInterrupt as e:
            print(f'[error] : {e}')
            continue

    server_sock.close()


# ---- helping function ----

def create_server_socket(HOST, PORT):

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()

    return server_socket

# ---- unite the create_server_socket and the server_loop in one function ----

def server(HOST, PORT):
    server_socket = create_server_socket(HOST, PORT)
    server_loop(server_socket)



# ----- [ INTEGRATION TESTING ] -----


# ---- test 1 - verify that server is running and connecting with everything ----
def test_server_creates_socket_and_calls_loop(mocker):
    mock_socket_class = mocker.patch('validation_refac.socket.socket')
    mock_socket_instance = mock_socket_class.return_value
    mock_server_loop = mocker.patch('validation_refac.server_loop')

    server('localhost', 8000)

    mock_socket_class.assert_called_once_with(socket.AF_INET, socket.SOCK_STREAM)
    mock_socket_instance.bind.assert_called_once_with(('localhost', 8000))
    mock_server_loop.assert_called_once_with(mock_socket_instance)



# ---- test 2 - verify that server_accept_loop is working great ----
def test_server_accept_loop(mocker):
    mock_client = mocker.MagicMock()
    mock_addr = ("127.0.0.1", 9999)
    mock_clients = []

    mock_threading = mocker.patch('validation_refac.threading')
    mock_server_socket = mocker.MagicMock()

    mock_server_socket.accept.side_effect = [
        (mock_client, mock_addr),
        Exception("stop")
    ]

    server_accept_loop(mock_server_socket, mock_clients)

    assert mock_server_socket.accept.call_count == 2
    assert mock_client in mock_clients

    mock_threading.Thread.assert_called_once_with(
        target=client_management,
        args=(mock_client, mock_addr, mock_clients),
        daemon=True
    )
    mock_threading.Thread.return_value.start.assert_called_once()



# ---- test 3 - verify create_server_socket configures correctly ----
def test_create_server_socket(mocker):
    mock_socket_class = mocker.patch('validation_refac.socket.socket')
    mock_socket_instance = mock_socket_class.return_value

    result = create_server_socket('localhost', 9000)

    mock_socket_class.assert_called_once_with(socket.AF_INET, socket.SOCK_STREAM)
    mock_socket_instance.setsockopt.assert_called_once_with(
        socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
    )
    mock_socket_instance.bind.assert_called_once_with(('localhost', 9000))
    mock_socket_instance.listen.assert_called_once()
    assert result == mock_socket_instance


# if __name__ == "__main__":  
#     server('localhost', 3001)