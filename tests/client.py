#  Код клиента (client.py)
#import os
import socket
from time import time, sleep
import threading

""" return codes: 
 0  - ошибка
 1  - планированное прерывание
 2  - второй конец закрыл соеденение
"""

MSGS_PATH = "msgs.txt"
addr = ('127.0.0.1', 2000)
sct = None

msgs = []

update_flag:bool = False

class datatools:
    def add(self, filepath=MSGS_PATH, data="null"):
      global msgs
      with open(filepath, 'a', encoding='utf-8') as logFile:
          msgs.append(data)

    def read(self, filepath=MSGS_PATH):
      try:
        global msgs
        with open(filepath, 'r', encoding='utf-8') as logFile:
            msgs = logFile.readlines()
      except FileNotFoundError: 
        self.add(filepath, " create msgs file ")


def handle():
    global sct
    try:
      def listen():
          global sct
          while True:
              pac = sct.recv(1024) # принятие 
              if not pac:
                  print('server closed connection')
                  return 2
              try: text = pac.decode('utf-8', errors='replace')
              except Exception: text = repr(pac)
              else:
                   global msgs
                   msgs.append(text)
                   print('\033[32m server:', text, '\033[0m')
          
      def write():
          global sct
          while True:
              msg = input('> ')
              if msg == 'close': break
              if not msg: continue
              sct.sendall(msg.encode('utf-8')) # отправка


      def output_history():
        def output():
            datatools.read(MSGS_PATH)
            for msg in msgs:
                print(msg)

        while True:
          global update_flag
          if update_flag == True:  
              output()


      listen_thr = threading.Thread(target=listen, name='thr-api', daemon=True)
      listen_thr.start() # start listen
      write_thr = write() # start write
      listen_thr.join()

    except KeyboardInterrupt:
        print('\n KeyboardInerrupt')
        return 1
    except Exception as err:
        print(f"\033[31m{type(err).__name__}\033[33m: {err}\033[0m")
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

  return 2
  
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
  

