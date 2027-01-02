"""Serve only the isolated app on an ephemeral loopback port."""
import socket
import subprocess
import threading
import time

import uvicorn

from scripts.offline import isolated_app


def main():
    with isolated_app() as app, socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]})
        worker.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(.05)
            if not server.started:
                raise RuntimeError("Local test server did not start")
            subprocess.run(["node", "tests/browser.cjs", str(sock.getsockname()[1])],
                           check=True, timeout=200)
        finally:
            server.should_exit = True
            worker.join()


if __name__ == "__main__":
    main()
