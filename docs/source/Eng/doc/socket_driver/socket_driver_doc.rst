TCP server
==========

The TCP server runs action lists sent by another process. Any language that can open a socket can drive WebRunner this
way.

Start the server
----------------

.. code-block:: python

    import threading

    from je_web_runner import start_web_runner_socket_server

    server = start_web_runner_socket_server(host="localhost", port=9941, auth_token="a-long-random-token")
    threading.Event().wait()     # the server runs in a daemon thread, so keep the program alive

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Parameter
     - Default
     - Meaning
   * - ``host``
     - ``"localhost"``
     - Address to listen on
   * - ``port``
     - ``9941``
     - Port to listen on; ``0`` picks a free one, given by ``server.server_address``
   * - ``auth_token``
     - ``None``
     - When set, every request must carry it
   * - ``certfile``, ``keyfile``
     - ``None``
     - PEM files; TLS is used when both are given

.. warning::

   Whoever can reach the port can run any command, JavaScript included. Keep the server on ``localhost``. If it has to
   be reachable from other machines, set ``auth_token`` and TLS.

Send actions from Python
------------------------

.. code-block:: python

    import json
    import socket

    from je_web_runner import send_command

    actions = [
        ["WR_new_driver", {"webdriver_name": "chrome"}],
        ["WR_to_url", {"url": "https://example.com"}],
        ["WR_get_title"],
        ["WR_quit_all"],
    ]
    with socket.create_connection(("localhost", 9941)) as connection:
        reply = send_command(connection, json.dumps(actions), auth_token="a-long-random-token")
    print(reply.decode("utf-8"))

The reply has one line for each action: its result, or its error, as text. ``send_command`` handles one command per
connection. ``encode_frame`` and ``read_frame`` are the two halves it is made of.

The protocol
------------

A request is a header line with the length of the body in bytes, then the body:

.. code-block:: text

    WRLEN <bytes>
    <body>

The body is the action list as UTF-8 JSON. With ``auth_token`` set, the token and a newline come before it. The reply
has the same form.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Case
     - What happens
   * - The token is missing or wrong
     - The reply is ``unauthorized`` and nothing runs
   * - The body is ``quit_server``
     - The server stops
   * - The request is larger than 8 MiB
     - It is dropped
   * - The client sends nothing for 30 seconds
     - The connection is closed

Clients written for older versions may send the JSON without the header. They receive each result followed by a newline,
then the line ``Return_Data_Over_JE``. New clients should send the header: without it the server has to guess where a
request ends.
