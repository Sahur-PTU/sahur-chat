#  Код клиента (client.py)
#import os
import socket
from time import time, sleep
import threading

filename = "data/output.txt"
addr = ('127.0.0.1', 2000)

sct = None

def handle():
    global sct
    try:
      print('connected')

      def listen():
          global sct
          while True:
              pac = sct.recv(1024)
              if not pac:
                  print('server closed connection')
                  break
              else:
                  print('server:', pac.decode('utf-8')) # принятие 
          

      def write():
          global sct
          while True:
              msg = input('> ')
              if msg == 'close': break
              if not msg: continue
              sct.sendall(msg.encode('utf-8')) # отправка

      listen_thr = threading.Thread(target=listen, name='thr-api', daemon=True)
      listen_thr.start() # start listen
      write_thr = write() # start write
      listen_thr.join()

    except KeyboardInterrupt:
        print('\n bye')
        return 1
    finally:
        sct.close()



def start_tun():
      timeStamp = time()
      global sct
      sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
      print("connecting...")
      sct.connect((addr[0], addr[1]))
      handle()


def main():
        start_tun()

        print('end')

  
if __name__ == "__main__":
    main()
  

