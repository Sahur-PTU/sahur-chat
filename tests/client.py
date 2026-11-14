#  Код клиента (client.py)
#import os
import socket
from time import time, sleep

filename = "data/output.txt"
server_ip = '127.0.0.1'
server_port = 2000


def start_tun():
  sct = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  sct.connect((server_ip, server_port))
  print('connected')
  try:
      while True:
        msg = input('> ')
        if msg == 'close': break
        if not msg: continue
        sct.sendall(msg.encode('utf-8')) # отправка

        pac = sct.recv(1024)
        if not pac:
            print('server closed connection')
            break
        print('server:', pac.decode('utf-8')) # принятие 
  except KeyboardInterrupt:
    print('\nbye')
    return 0
  finally:
    sct.close()

start_tun()
print('end')
