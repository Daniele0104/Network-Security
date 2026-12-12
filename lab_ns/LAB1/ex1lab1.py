import socket 
import threading 

# listen on all interfaces
bind_ip = "0.0.0.0"  
bind_port = 9001

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM) 
server.bind((bind_ip, bind_port)) 
# queue up to 100 pending connections
server.listen(100)   

# dictionary to store the key-value pairs
mapSet={}

# protects from concurrent client access
db_lock = threading.Lock()   

print(f"Listening on port {bind_ip} : {bind_port}")                            


def handle_client(client_socket): 
    # serve one client until it disconnects
    loop=True

    # create a buffered reader
    rfile = client_socket.makefile("rb")

    
    # cycle to not close the connection after the first request
    while loop:
        request = rfile.readline()
        print(request)

        # check if the request is empty
        if not request:
            break

        # strip the requests to remove any whitespace or newline characters
        clean_request = request.strip()
       
        if not clean_request:
            continue

        # check the request
        if clean_request == b"PING":
            response = b"PONG\n"
            print(response)
            client_socket.send(response)

        elif clean_request.startswith(b"SET"):
            # check if the request has the correct format
            splitted = clean_request.split(b" ", 2)
            if len(splitted) >= 3:
                # avoid race conditions
                with db_lock:
                    mapSet[splitted[1]] = splitted[2]
                response = b"OK\n"
                print(response)
                client_socket.send(response)
            else:
                response = b"ERR\n"
                print(response)
                client_socket.send(response)
            
        elif clean_request.startswith(b"ECHO"):
            # send back the text that follows "ECHO"
            # check if the request has the correct format
            splitted = clean_request.split(b" ", 1)
            if len(splitted) >= 2:
                response = splitted[1] + b"\n"
            else:
                response = b"\n"
            print(response)
            client_socket.send(response)

        elif clean_request.startswith(b"GET"):
            # read a key from the map
            # check if the request has the correct format
            splitted = clean_request.split(b" ")
            if len(splitted) == 2:
                with db_lock:
                    value = mapSet.get(splitted[1])

                if value is not None:
                    response = value + b"\n"
                    print(response)
                    client_socket.send(response)
                else:
                    response = b"NOT_FOUND\n"
                    print(response)
                    client_socket.send(response)
            else:
                response = b"ERR\n"
                print(response)
                client_socket.send(response)

        else:
            response = b"ERR\n"
            print(response)
            client_socket.send(response) 

        if(clean_request == b''):
            loop=False
        
while True: 
    # accept a client and handle it in a new thread
    client, addr = server.accept() 
    print(f"Accepted connection from: {addr[0]}:{addr[1]}")
    # start a thread for this client
    client_handler = threading.Thread(target=handle_client, args=(client,))
    client_handler.start() 