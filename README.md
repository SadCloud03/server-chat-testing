## Testing practice with a Chat in real time Repo.
---

### About
This is a refactor of my previous work in a real-time chat with TCP sockets in Python. It was time to learn to do proper testing, implementing a TDD workflow, and practicing unit testing and integration testing, alongside working in practice on my debugging skills.

## Testing, TDD workflow and debugging skills practice on a real-time TCP chat
---

### Repository structure
* /client_server_code
    * `client_class.py`
    * `server_class.py`
    * `test_client_class.py`
    * `test_server_class.py`
    * /functions
        * `server_functions.py`
        * `client_functions.py`
        * `test_server_functions.py`
        * `test_client_functions.py`
* `red_green_refac.py`
* `validation_refac.py`
* `conftest.py`
* `.gitignore`
* `README.md`
---

### Features & Exercise Milestones
* **Implement a TDD workflow — write tests first, then implement the minimum code to pass them**
* **Practice unit testing on socket and threading logic using mocks**
* **Practice integration testing connecting the server creation, accept loop, and terminal loop**
* **Debug real concurrency issues — race conditions, port binding errors, zombie processes**
* **Implement a clean server shutdown via `/salir` command that propagates through socket close**
* **Prevent accidental process suspension with SIGTSTP signal handling**

### Requirements
* **Python** (v3.10 or higher)
* **pytest** (for running tests)
* **pytest-mock** (for mocking in tests)

### Dependencies
* **pytest** : ^8.x
* **pytest-mock** : ^3.x

### Setup & Execution
1. **Clone the repo**
```bash
git clone https://github.com/SadCloud03/server-chat-testing.git
cd server-chat-testing
```
2. **Create and activate virtual environment**
```bash
python3 -m venv .venv
source .venv/bin/activate
```
3. **Install dependencies**
```bash
pip install pytest pytest-mock
```
4. **Run the tests**
```bash
pytest -v
```
5. **Run the server**
```bash
python3 validation_refac.py
```
```
* The server starts on localhost:55000
* Type /salir to shut down the server cleanly
* Ctrl+C is handled — the server keeps running
* Ctrl+Z is blocked — use /salir to exit
```