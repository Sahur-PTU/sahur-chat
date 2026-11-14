#  Код сервера (server.py):
#import requests
#import os
import socket
from time import time, sleep

connections = {}

filename = "data/output.txt"
addr = ('127.0.0.1', 2000)

  
def handle(user, addr, cid):
    connections[cid] = {"ip": addr[0], "port": addr[1], "status": True}
    print(connections[cid])
    try:
        while True:
            pac = user.recv(1024)
            if not pac:
                print('client disconnected')
                break
            try: text = pac.decode('utf-8', errors='replace')
            except Exception: text = repr(pac)
            print('client:', text)

            try: reply = input('>> ')
            except EOFError: reply = '' # фон/без терминала
            if reply == 'close': return 'close'
            if not reply: continue
            user.sendall(reply.encode('utf-8'))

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
    sct.listen()
    print("waiting...")
    try: # всё пошел обмен поехал
        while True: 
            user, address = sct.accept()
            cid += 1
            print(f'connected: {address}')
            if handle(user, address, cid) == 'close':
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