# Lab 5: HTTP Web Proxy Server (with caching)
# Htet Soe Lin (6705140023) - 192-442 Server Operating System
#
# Run:   python ProxyServer.py localhost
# Test:  open http://localhost:8888/www.example.com in your browser
#        1st time -> cache MISS (fetched from the web server, saved to ./cache/)
#        2nd time -> cache HIT  ("Read from cache")

from socket import *
import sys
import os

if len(sys.argv) <= 1:
    print('Usage : "python ProxyServer.py server_ip"\n[server_ip : It is the IP Address Of Proxy Server')
    sys.exit(2)

PORT = 8888
CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

# Create a server socket, bind it to a port and start listening
tcpSerSock = socket(AF_INET, SOCK_STREAM)
# Fill in start.
tcpSerSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)   # allow quick restart on the same port
tcpSerSock.bind((sys.argv[1], PORT))                 # e.g. ('localhost', 8888)
tcpSerSock.listen(5)                                 # queue up to 5 waiting clients
# Fill in end.

while 1:
    # Start receiving data from the client
    print('Ready to serve...')
    tcpCliSock, addr = tcpSerSock.accept()
    print('Received a connection from:', addr)
    # Fill in start.
    message = tcpCliSock.recv(4096).decode(errors="ignore")
    # Fill in end.
    print(message)

    if not message.split():          # browser opened a connection but sent nothing
        tcpCliSock.close()
        continue

    # Extract the filename from the given message
    print(message.split()[1])
    filename = message.split()[1].partition("/")[2]     # "/www.example.com/page" -> "www.example.com/page"
    print(filename)
    if filename == "" or filename == "favicon.ico":       # ignore the browser's icon request
        tcpCliSock.close()
        continue

    fileExist = "false"
    cachefile = os.path.join(CACHE_DIR, filename.replace("/", "_"))   # one cache file per URL
    print(cachefile)

    try:
        # Check whether the file exists in the cache
        f = open(cachefile, "rb")
        outputdata = f.read()
        f.close()
        fileExist = "true"
        # ProxyServer finds a cache hit and sends the saved response to the client
        # Fill in start.
        tcpCliSock.sendall(outputdata)    # the cached copy already includes the status line and headers
        # Fill in end.
        print('Read from cache')

    # Error handling for file not found in cache
    except IOError:
        if fileExist == "false":
            # Create a socket on the proxyserver
            # Fill in start.
            c = socket(AF_INET, SOCK_STREAM)
            # Fill in end.
            hostn, _, path = filename.partition("/")     # host = "www.example.com", path = "page"
            print(hostn)
            try:
                # Connect to the socket to port 80
                # Fill in start.
                c.connect((hostn, 80))
                # Fill in end.

                # Ask port 80 for the file requested by the client
                request = ("GET /" + path + " HTTP/1.0\r\n"
                           "Host: " + hostn + "\r\n"
                           "Connection: close\r\n\r\n")
                c.sendall(request.encode())

                # Read the response into buffer
                # Fill in start.
                buffer = b""
                while True:
                    data = c.recv(4096)
                    if not data:          # server closed the connection = whole response received
                        break
                    buffer += data
                # Fill in end.

                # Create a new file in the cache for the requested file.
                # Also send the response in the buffer to client socket and the corresponding file in the cache
                tmpFile = open(cachefile, "wb")
                # Fill in start.
                tmpFile.write(buffer)          # save to cache for next time
                tmpFile.close()
                tcpCliSock.sendall(buffer)     # forward the response to the browser
                print('Fetched from web server and saved to cache')
                # Fill in end.
            except Exception as e:
                print("Illegal request:", e)
                # HTTP response message for a host we cannot reach
                tcpCliSock.sendall(b"HTTP/1.0 502 Bad Gateway\r\nContent-Type: text/html\r\n\r\n"
                                   b"<h1>502 Bad Gateway</h1>")
            finally:
                c.close()
        else:
            # HTTP response message for file not found
            # Fill in start.
            tcpCliSock.sendall(b"HTTP/1.0 404 Not Found\r\nContent-Type: text/html\r\n\r\n"
                               b"<h1>404 Not Found</h1>")
            # Fill in end.

    # Close the client socket
    tcpCliSock.close()

# Close the server socket
# Fill in start.
tcpSerSock.close()
# Fill in end.
