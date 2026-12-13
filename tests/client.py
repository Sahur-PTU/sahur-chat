#  Код клиента (client.py)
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

def handle(sct):
    try:

        def output():
            system(clearOutput)
            file_read(MSGS_PATH)
            print(msgs)
            for msg in msgs:
                if msg.startswith('server'):
                    print('\033[35m', msg, '\033[0m')
                else: print('\033[32m', msg, '\033[0m')
        

        def listen(sct):
            while True:
                try:
                  pac = sct.recv(1024) # принятие 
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

                        
        def write(sct):
            while True:
              try:
                msg = input('> ')
                if msg == 'close': return 2
                if msg == '' or msg == ' ': continue

                msg = "client : "+msg
                sct.sendall(msg.encode('utf-8')) # отправка
                file_add(MSGS_PATH, msg)
                output()
              except KeyboardInterrupt: 
                  print('KeyboardInterrupt')
                  return 1


        listen_thr = threading.Thread(target=listen, args=(sct), name='thr-api', daemon=True)
        listen_thr.start() # start listen
        print(threading.enumerate())
        write_thr = write(sct) # start write

    except KeyboardInterrupt:
        print('\n KeyboardInerrupt')
        return 1
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
        return 0
    finally:
        sct.close()



def start_tun():
    try:
        timeStamp = time()
        global sct
        sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        print("connecting...")
        sct.connect((addr[0], addr[1]))
        print('connected')
        handle(sct)

    except KeyboardInterrupt: return 1
    
    except TimeoutError: # В Python < 3.10 использовалось socket.timeout
       print("Время ожидания подключения истекло.")
    except Exception as err:
       print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")

    



def main():
  start_tun()

  return 1
  
  try:
      while True:
          print("[1] - start")
          print("[2] - ")
          de = input(" />")

          if de == '1': start_tun()
          elif de == '2': pass

  except KeyboardInterrupt: return 1


  
if __name__ == "__main__":
    main()
    print('end')
  

