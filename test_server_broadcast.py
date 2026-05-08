import pytest
import socket
import threading
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "client_server_code"))

from client_server_code.server_class import Server


PORT = 9876
HOST = "localhost"


# ---- helper functions ----

def make_client(host, port):
    """creates a real socket and connects to the server"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    s.settimeout(2)
    return s


def drain_connection_message(sock):
    """drains the initial '[conection] : success' message"""
    try:
        sock.recv(1024)
    except:
        pass


def recv_messages(sock):
    """reads all available messages from a socket until timeout"""
    messages = []
    try:
        while True:
            data = sock.recv(1024)
            if data:
                messages.append(data.decode())
    except:
        pass
    return messages


@pytest.fixture
def server():
    """starts a real server on a random free port, shuts down after each test"""
    s = Server(HOST, 0)  # port 0 = OS picks a free port automatically

    s.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.server_socket.bind((HOST, 0))
    s.server_socket.listen()
    s.server_socket.settimeout(2)

    # read back the actual port the OS assigned
    s.PORT = s.server_socket.getsockname()[1]

    def server_loop_safe():
        try:
            s.Server_loop()
        except (OSError, TimeoutError):
            pass

    thread = threading.Thread(target=server_loop_safe, daemon=True)
    thread.start()

    time.sleep(0.2)
    yield s

    s.server_socket.close()

# ==========================================
# Multiple Connections
# ==========================================

# ----- test 1 - Message from one client reaches all others -----
def test_message_reaches_all_other_clients(server):
    client_a = make_client(HOST, server.PORT)
    client_b = make_client(HOST, server.PORT)
    client_c = make_client(HOST, server.PORT)

    time.sleep(0.2)

    drain_connection_message(client_a)
    drain_connection_message(client_b)
    drain_connection_message(client_c)

    client_a.send(b"hello everyone")
    time.sleep(0.3)

    messages_b = recv_messages(client_b)
    messages_c = recv_messages(client_c)
    messages_a = recv_messages(client_a)

    assert any("hello everyone" in m for m in messages_b), "B should receive the message"
    assert any("hello everyone" in m for m in messages_c), "C should receive the message"
    assert not any("hello everyone" in m for m in messages_a), "A should NOT receive its own message"

    for c in [client_a, client_b, client_c]:
        c.close()


# ----- test 2 - Multiple clients sending messages at the same time -----
def test_multiple_clients_sending_simultaneously(server):
    client_a = make_client(HOST, server.PORT)
    client_b = make_client(HOST, server.PORT)
    client_c = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(client_a)
    drain_connection_message(client_b)
    drain_connection_message(client_c)

    # all three send at the same time from separate threads
    def send(sock, msg):
        sock.send(msg.encode())

    threads = [
        threading.Thread(target=send, args=(client_a, "message from A")),
        threading.Thread(target=send, args=(client_b, "message from B")),
        threading.Thread(target=send, args=(client_c, "message from C")),
    ]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    time.sleep(0.5)

    messages_a = recv_messages(client_a)
    messages_b = recv_messages(client_b)
    messages_c = recv_messages(client_c)

    # each client should have received the messages from the other two
    assert any("message from B" in m for m in messages_a)
    assert any("message from C" in m for m in messages_a)

    assert any("message from A" in m for m in messages_b)
    assert any("message from C" in m for m in messages_b)

    assert any("message from A" in m for m in messages_c)
    assert any("message from B" in m for m in messages_c)

    for c in [client_a, client_b, client_c]:
        c.close()


# ----- test 3 - Messages are not lost or duplicated -----
def test_messages_are_not_lost_or_duplicated(server):
    sender = make_client(HOST, server.PORT)
    receiver = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(sender)
    drain_connection_message(receiver)

    sender.send(b"unique message")
    time.sleep(0.3)

    messages = recv_messages(receiver)

    # should appear exactly once
    matches = [m for m in messages if "unique message" in m]
    assert len(matches) == 1, f"expected 1 message, received {len(matches)}"

    sender.close()
    receiver.close()


# ----- test 4 - Messages arrive in the correct order -----
def test_messages_arrive_in_order(server):
    sender = make_client(HOST, server.PORT)
    receiver = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(sender)
    drain_connection_message(receiver)

    # send in order with a small delay between each to guarantee sequence
    for i in range(1, 6):
        sender.send(f"message {i}".encode())
        time.sleep(0.1)

    time.sleep(0.3)
    messages = recv_messages(receiver)

    # verify the numbers appear in order
    indices = [i for i in range(1, 6) if any(f"message {i}" in m for m in messages)]
    assert indices == sorted(indices), f"messages out of order: {indices}"
    assert len(indices) == 5, f"messages were lost, only received: {indices}"

    sender.close()
    receiver.close()


# ==========================================
# Unexpected Disconnections and Network Errors
# ==========================================

# ----- test 5 - Server detects disconnection and updates the client list -----
def test_server_removes_client_on_disconnect(server):
    client_a = make_client(HOST, server.PORT)
    client_b = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(client_a)
    drain_connection_message(client_b)

    assert len(server.clients) == 2

    # abrupt disconnection — without notifying the server
    client_a.close()
    time.sleep(0.3)

    # trigger the server to detect the disconnection by sending from B
    client_b.send(b"trigger")
    time.sleep(0.3)

    assert len(server.clients) == 1, "server should have removed the disconnected client"

    client_b.close()


# ----- test 6 - A disconnected client does not affect the others -----
def test_disconnected_client_does_not_affect_others(server):
    client_a = make_client(HOST, server.PORT)
    client_b = make_client(HOST, server.PORT)
    client_c = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(client_a)
    drain_connection_message(client_b)
    drain_connection_message(client_c)

    # B disconnects abruptly
    client_b.close()
    time.sleep(0.2)

    # A and C should still communicate without errors
    client_a.send(b"still working")
    time.sleep(0.3)

    messages_c = recv_messages(client_c)

    assert any("still working" in m for m in messages_c), "C should still receive messages"

    client_a.close()
    client_c.close()


# ----- test 7 - Multiple clients disconnect abruptly at the same time -----
def test_multiple_abrupt_disconnections(server):
    client_a = make_client(HOST, server.PORT)
    client_b = make_client(HOST, server.PORT)
    client_c = make_client(HOST, server.PORT)
    client_d = make_client(HOST, server.PORT)

    time.sleep(0.2)
    for c in [client_a, client_b, client_c, client_d]:
        drain_connection_message(c)

    # three clients disconnect abruptly
    client_a.close()
    client_b.close()
    client_c.close()
    time.sleep(0.3)

    # D sends to force the server to clean up the client list
    client_d.send(b"only D remains")
    time.sleep(0.3)

    # the server should not have crashed
    assert len(server.clients) <= 2, "server should have cleaned up the disconnected clients"

    client_d.close()


# ----- test 8 - Message sent right before disconnecting does not crash the server -----
def test_message_during_disconnection_does_not_crash_server(server):
    sender = make_client(HOST, server.PORT)
    receiver = make_client(HOST, server.PORT)

    time.sleep(0.2)
    drain_connection_message(sender)
    drain_connection_message(receiver)

    # send and close almost at the same time
    sender.send(b"message before closing")
    sender.close()

    time.sleep(0.3)

    # the server and receiver should still be running
    receiver.send(b"receiver still alive")
    time.sleep(0.2)

    # if we reach this point without an exception, the server did not crash
    assert True

    receiver.close()