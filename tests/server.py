#  Код сервера (server.py):
#import requests
#import os
import socket
from time import time, sleep
from datetime import datetime
import threading

""" return codes: 
 0  - ошибка
 1  - планированное прерывание
 2  - этот конец закрыл соеденение
 3  - второй конец закрыл соеденение
"""

connections = {}

MSGS_PATH = "msgs.txt"
addr = ('127.0.0.1', 2000)
user = None

msgs = []


def file_add(filepath=MSGS_PATH, data="null"):
        global msgs
        with open(filepath, 'a', encoding='utf-8') as logFile:
            logFile.write(data)

def file_read(filepath=MSGS_PATH):
      try:
        global msgs
        with open(filepath, 'r', encoding='utf-8') as logFile:
            msgs = logFile.readlines()
      except FileNotFoundError: 
        file_add(filepath, "create msgs file")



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
                            return 3
                        try: text = pac.decode('utf-8', errors='replace')
                        except Exception: text = repr(pac)
                        else: 
                            global msgs
                            msgs.append(text)
                            file_add(MSGS_PATH, text)
                            update_flag = True
                            
                            def output():
                                file_read(MSGS_PATH)
                                for msg in msgs:
                                    if msg.startswith('server'):
                                        print('\033[32m', text, '\033[0m')
                                    else:
                                        print('\033[35m', text, '\033[0m')
                            
                            if update_flag == True: 
                                output()
                                update_flag = False
                    
            def write():
                    global user
                    while True:
                        try: reply = input('>> ')
                        except EOFError: reply = '' 
                        if reply == 'close': return 2
                        if not reply: continue
                        user.sendall(reply.encode('utf-8'))


            listen_thr = threading.Thread(target=listen, name='thr-api', daemon=True)
            listen_thr.start() # start listen
            write_thr = write() # start write
            listen_thr.join()

    except ConnectionResetError:
        print('connection reset')
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
        return 0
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
            new_tun = handle(address, cid)
            if new_tun == 'close': return 3

    except KeyboardInterrupt:
        print('\n KeyboardInerrupt')
        return 1
    finally:
        sct.close() # закрываем слушающий сокет





if __name__ == "__main__":
    start_tun()

    print(connections)
    print('end')


