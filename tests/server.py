#  Код сервера (server.py):
from os import system, name
import socket
import time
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
update_flag:bool = False


def file_add(filepath=MSGS_PATH, data="null"):
        global msgs
        global update_flag 
        with open(filepath, 'a', encoding='utf-8') as logFile:
            logFile.write(data+'\n')
            msgs.append(data)
            update_flag = True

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
    try:
            def listen(user): # Принятие
                    while not stop_event.is_set():
                        try:
                            pac = user.recv(1024) 
                            if not pac:
                                print('\n user closed connection')
                                return 3
                        except OSError:
                            print('\n user closed connection')
                            return 3
                                      
                        try: text = pac.decode('utf-8', errors='replace')
                        except Exception: 
                            text = repr(pac)
                            return 0
                        else: 
                            file_add(MSGS_PATH, text)
                        finally: stop_event.set()
                   
            def write(user): # Отправка
                    while not stop_event.is_set():
                        try:
                            msg = input('>> ')
                            if msg == 'close': return 2
                            if msg == '' or msg == ' ': continue

                            msg = "server : "+msg
                            user.sendall(msg.encode('utf-8'))
                            file_add(MSGS_PATH, msg)
                        except (EOFError, KeyboardInterrupt):
                            print('KeyboardInterrupt')
                            break
                        finally: stop_event.set()

            def output(): # Вывод
                    while not stop_event.is_set():
                        global update_flag
                        if update_flag == True:
                            system(clearOutput)
                            file_read(MSGS_PATH)
                            for msg in msgs:
                              if msg.startswith('server'):
                                  print('\033[35m', msg, '\033[0m')
                              else: print('\033[32m', msg, '\033[0m')
                            update_flag = False
                        stop_event.wait(0.05)

            stop_event = threading.Event()
            listen_thr = threading.Thread(target=listen, args=(user,), daemon=True)
            write_thr = threading.Thread(target=write, args=(user, ), daemon=True)
            output_thr = threading.Thread(target=output, daemon=True)
            listen_thr.start() # start listen
            write_thr.start() # start write
            output_thr.start() # start output
            print(f"[{threading.active_count()}] {threading.enumerate()}")

            try: stop_event.wait()  # ← (3) главный поток ждёт сигнала
            except KeyboardInterrupt: pass
            finally: stop_event.set()  # ← (4) страховка
            try: user.shutdown(socket.SHUT_RDWR)  # ← мягко сообщаем пиру «я закончил»
            except OSError: pass
            user.close()

    except ConnectionResetError:
        print('connection reset')
        return 3
    except KeyboardInterrupt:
        print('\n [u] KeyboardInerrupt')
        return 1
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
        return 0
    finally:
        connections[cid]['status'] = False
        print(connections[cid])
        user.close() # резервное закрытие 

def start_server(addr):
    try: 
        cid = 0
        sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # создание TCP-туннеля
        sct.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # чтобы порт не висел после падения
        sct.bind(addr) 
        sct.listen() # слушаем запросы 
        print(f" server is started / {addr[0]} : {addr[1]} / waiting...")
        while True:
            user, address = sct.accept() 
            cid += 1
            print(f'\033[32m connected:\033[0m [{cid}] {address[0]} : {address[1]}')
            connections[cid] = {"ip": address[0], "port": address[1], "status": True}
            #new_tun = handle(user, address, cid)
            new_tun = threading.Thread(target=handle, args=(user, address, cid), daemon=True)
            new_tun.start() # всё пошел обмен поехал

    except KeyboardInterrupt:
        print('\n [m] KeyboardInterrupt')
        return 1
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
    finally:
        sct.close() # закрываем слушающий сокет





if __name__ == "__main__":
    start_server(addr)

    print(connections)
    print('end')
