#  Код сервера (server.py):
#import requests
#import os
import socket
from time import time, sleep
import threading

connections = {}

filename = "data/output.txt"
addr = ('127.0.0.1', 2000)

user = None
  
def handle(address, cid):
    global user
    connections[cid] = {"ip": address[0], "port": address[1], "status": True}
    print(connections[cid])
    try:
            def listen():
                    global user
                    while True:
                        pac = user.recv(1024)
                        if not pac:
                            print('client disconnected')
                            break
                        try: text = pac.decode('utf-8', errors='replace')
                        except Exception: text = repr(pac)
                        else: print('client:', text)
                    
            def write():
                    global user
                    while True:
                        try: reply = input('>> ')
                        except EOFError: reply = '' # фон/без терминала
                        if reply == 'close': return 'close'
                        if not reply: continue
                        user.sendall(reply.encode('utf-8'))

            
            listen_thr = threading.Thread(target=listen, name='thr-api', daemon=True)
            listen_thr.start() # start listen
            write_thr = write() # start write
            listen_thr.join()

    except ConnectionResetError:
        print('connection reset')
    finally:
        connections[cid]['status'] = False
        print(connections[cid])
        user.close() # единственное место закрытия

def start_tun():
    cid = 0
    sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # создание TCP-туннеля
    sct.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # чтобы порт не висел после падения
    sct.bind(addr) 
    sct.listen() # слушаем запросы 
    print("waiting...")
    try: # всё пошел обмен поехал
        while True: 
            global user
            user, address = sct.accept()
            cid += 1
            print(f'connected: {address}')
            if handle(address, cid) == 'close':
                return
    except KeyboardInterrupt:
        print('\nbye')
    finally:
        sct.close() # закрываем слушающий сокет
        
if __name__ == "__main__":
  start_tun()
  print(connections)
  print('end')



"""
class user_tun:
  def __init__(self, client_name):
    self.client_name = client_name
    print(client_name)
"""