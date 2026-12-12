#  Код клиента (client.py)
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

MSGS_PATH = "msgs.txt"
addr = ('127.0.0.1', 2000)
sct = None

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


def handle():
    global sct
    try:
      def listen():
          global sct
          update_flag:bool = False
          while True:
              pac = sct.recv(1024) # принятие 
              if not pac:
                  print('server closed connection')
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
          global sct
          while True:
              msg = input('> ')
              if msg == 'close': return 2
              if not msg: continue
              sct.sendall(msg.encode('utf-8')) # отправка


      listen_thr = threading.Thread(target=listen, name='thr-api', daemon=True)
      listen_thr.start() # start listen
      write_thr = write() # start write
      listen_thr.join()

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
      sleep(0.5)
      timeStamp = time()
      global sct
      sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
      print("connecting...")
      sct.connect((addr[0], addr[1]))
      print('connected')
      handle()

    except KeyboardInterrupt: return 1
    
    except TimeoutError: # В Python < 3.10 использовалось socket.timeout
       print("Время ожидания подключения истекло.")
    except Exception as err:
       print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
    finally:
       sct.close()
    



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
  

