#  Код сервера (server.py):
#import requests
from os import system, name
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
if name == 'nt': clearOutput = 'cls'
else: clearOutput = 'clear'

connections = {}

MSGS_PATH = "msgs.txt"
addr = ('127.0.0.1', 2000)

msgs = []


def file_add(filepath=MSGS_PATH, data="null"):
        global msgs
        with open(filepath, 'a', encoding='utf-8') as logFile:
            logFile.write(data+'\n')
            msgs.append(data)

def file_read(filepath=MSGS_PATH):
      try:
        global msgs
        with open(filepath, 'r', encoding='utf-8') as logFile:
            msgs = []
            for line in logFile.readlines():
              msgs.append(line.replace('\n', ''))
      except FileNotFoundError: 
        file_add(filepath, "create msgs file")



def handle(user, address, cid):
    connections[cid] = {"ip": address[0], "port": address[1], "status": True}
    print(connections[cid])
    try:
            def output():
                system(clearOutput)
                file_read(MSGS_PATH)
                print(msgs)
                for msg in msgs:
                    if msg.startswith('client'):
                        print('\033[32m', msg, '\033[0m')
                    else: print('\033[35m', msg, '\033[0m')

            def listen(user):
                    while True:
                        try:
                            pac = user.recv(1024) # принятие 
                            if not pac:
                                print('server closed connection')
                                return 3
                        except ConnectionResetError: 
                            print('server closed connection')
                            return 3
                                      
                        try: text = pac.decode('utf-8', errors='replace')
                        except Exception: 
                             text = repr(pac)
                             return 0
                        else: 
                            file_add(MSGS_PATH, text)
                            output()

   
            def write(user):
                    while True:
                        msg = input('>> ')
                        if msg == 'close': return 2
                        if msg == '' or msg == ' ': continue

                        msg = "server : "+msg
                        user.sendall(msg.encode('utf-8'))
                        file_add(MSGS_PATH, msg)
                        output()


            listen_thr = threading.Thread(target=listen, args=(user), name='thr-api', daemon=True)
            listen_thr.start() # start listen
            write_thr = write(user) # start write

    except ConnectionResetError:
        print('connection reset')
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
    finally:
        connections[cid]['status'] = False
        print(connections[cid])
        user.close() # единственное место закрытия

def start_tun():
    try: 
        cid = 0
        sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # создание TCP-туннеля
        sct.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # чтобы порт не висел после падения
        sct.bind(addr) 
        sct.listen() # слушаем запросы 
        print("waiting...")
    
        while True:
            user, address = sct.accept() 
            cid += 1
            print(f'connected: {address}')
            new_tun = handle(user, address, cid)
            #new_tun = threading.Thread(target=handle, args=(user, address, cid), daemon=True)
            #new_tun.start() # всё пошел обмен поехал

    except KeyboardInterrupt:
        print('\n KeyboardInerrupt')
        return 1
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
    finally:
        sct.close() # закрываем слушающий сокет





if __name__ == "__main__":
    start_tun()

    print(connections)
    print('end')


