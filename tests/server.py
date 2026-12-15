#  Код сервера (server.py):
from os import system, name
import socket
import struct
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


def file_reset(filepath=MSGS_PATH, data="null"):
      global update_flag
      with open(filepath, 'w', encoding='utf-8') as logFile:
         logFile.write(data+'\n\n')
         update_flag = True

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



_HDR = struct.Struct('>I')       # unsigned int, big-endian, 4 байта
MAX_MSG = 1 << 20                # 1 MiB — потолок на сообщение

def send_msg(sock, text: str) -> None:
    msg = text.encode('utf-8')
    if len(msg) > MAX_MSG:
        raise ValueError(f"message too long: {len(msg)} > {MAX_MSG}")
    sock.sendall(_HDR.pack(len(msg)) + msg)

def _recv_exact(sock, n: int):
    """Прочитать ровно n байт. None — если соединение закрыто."""
    buf = bytearray(n)
    view = memoryview(buf)
    pos = 0
    while pos < n:
        got = sock.recv_into(view[pos:], n - pos)
        if got == 0:
            return None
        pos += got
    return bytes(buf)

def recv_msg(sock):
    """Прочитать одно сообщение. None — соединение закрыто."""
    header = _recv_exact(sock, _HDR.size)
    if header is None:
        return None
    (length,) = _HDR.unpack(header)
    if length > MAX_MSG:
        raise ValueError(f"bad frame length: {length}")
    msg = _recv_exact(sock, length)
    if msg is None:
        return None
    return msg.decode('utf-8', errors='replace')


def handle(user, address, cid):
    try:
            def listen(user): # Принятие
                    while not stop_event.is_set():
                        try:
                            text = recv_msg(user)
                            if text == None:
                                print('\n user '+str(cid)+' closed connection')
                                break
                        except OSError: 
                            print('\n server '+str(cid)+' closed connection')
                            break
                        else: 
                            if text == "clear":
                                file_reset("history is cleared")
                            else: file_add(MSGS_PATH, text)
                    stop_event.set(); print('listen')
                   
            def write(user): # Отправка
                    while not stop_event.is_set():
                        try:
                            msg = input('>> ')
                            if msg == 'close': break
                            if msg == '' or msg == ' ': continue

                            msg = "server : "+msg
                            send = send_msg(user, msg)
                            file_add(MSGS_PATH, msg)
                        except (EOFError, KeyboardInterrupt):
                            print('KeyboardInterrupt')
                            break
                    stop_event.set(); print('write')

            def output(): # Вывод
                    while not stop_event.is_set():
                        global update_flag
                        if update_flag == True:
                            system(clearOutput)
                            print(f'[{cid}] {address[0]} : {address[1]}')
                            file_read(MSGS_PATH)
                            for msg in msgs:
                              if msg.startswith('server'):
                                  print('\033[35m', msg, '\033[0m')
                              else: print('\033[32m', msg, '\033[0m')
                            update_flag = False
                        stop_event.wait(0.05)
                    print('output')

            stop_event = threading.Event()
            listen_thr = threading.Thread(target=listen, args=(user,), daemon=True)
            write_thr = threading.Thread(target=write, args=(user, ), daemon=True)
            output_thr = threading.Thread(target=output, daemon=True)
            listen_thr.start() # start listen
            write_thr.start() # start write
            output_thr.start() # start output
            print(f"[{threading.active_count()}] {threading.enumerate()}")

            try: stop_event.wait()  # главный поток ждёт сигнала
            except KeyboardInterrupt: pass
            finally: stop_event.set(); print('strahovka') # страховка
            try: user.shutdown(socket.SHUT_RDWR)  # мягко сообщаем пиру «я закончил»
            except OSError: pass
            user.close()

    except ConnectionResetError:
        print('connection is reset')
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
        print(f"\033[33m server is started \033[0m/ {addr[0]} : {addr[1]} / waiting...")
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
