 # Sahur-PTU Chat / history / v 0.3.2 / 18.08.2026

import os
import sys
import json
import time
import datetime
import threading
from colorama import init, Fore, Back, Style


smss = {}
local = { "login": {}, "status": "False", "system":'windows',
          "settings": {"mode":"manual_update", "theme":"standart"}, 
          "cache": {"channel":"0001", "username":"user_2"} }

def write_local() : # запись локальных данных
  with open('data/local.json', 'w', encoding='utf-8') as file:  
    json.dump(local, file, ensure_ascii=False, indent=2)
def read_local(): # чтение локальных данных
  try: 
    with open('data/local.json', 'r', encoding='utf-8') as file:
      data = json.load(file)
      local.clear()
      local.update(data)
  except FileNotFoundError: 
    print('файл "local" не найден'), time.sleep(1)
    _write_local = write_local()

def write() : # запись данных
  with open('data/smski.json', 'w', encoding='utf-8') as file:  
    json.dump(smss, file, ensure_ascii=False, indent=2)
def read() : # чтение данных
  try: 
    with open('data/smski.json', 'r', encoding='utf-8') as file:
      data = json.load(file)
      smss.clear()
      smss.update(data)
  except FileNotFoundError: 
    print('файл "smski" не найден'), time.sleep(1)
    _write = write()


def read_history() :
    def history():
      os.system('cls')
      read_sms = read()
      _read_local = read_local()
      channel, user = local['cache']['channel'], local['cache']['username']
      print(Fore.YELLOW+" Channel :", channel, Style.RESET_ALL)
      for smska in smss['channels'][channel]['msgs']:
        if smss['channels'][channel]['msgs'][smska]['name'] == user:
          print('['+smss['channels'][channel]['msgs'][smska]['time']+']',Fore.GREEN+smska,'@'+smss['channels'][channel]['msgs'][smska]['name']+':',smss['channels'][channel]['msgs'][smska]['msg'],Style.RESET_ALL)
        else:
          print('['+smss['channels'][channel]['msgs'][smska]['time']+']',Fore.BLUE+smska,'@'+smss['channels'][channel]['msgs'][smska]['name']+':',smss['channels'][channel]['msgs'][smska]['msg'],Style.RESET_ALL)
        time.sleep(0.05)

    channel = local['cache']['channel']
    history()
    while True:
      try: 
        time.sleep(1)
        _read = read()
        _read_local = read_local()
        count_msgs = len(smss['channels'][channel]['msgs'])
        if len(smss['channels'][channel]['msgs']) != count_msgs :
          _history = history()
      except KeyboardInterrupt: break


def sending():
    _read_local = read_local()
    channel, user = local['cache']['channel'], local['cache']['username']
    while True:
      new_msg = input(">")
      if new_msg == '': pass
      elif new_msg == ' ': return 0 # os._exit(1)
      elif new_msg.startswith("/"):
        pass
      else:   
        num = len(smss['channels'][channel]['msgs'])+1
        smss['channels'][channel]['msgs'][num] = {'name':user,'num':num,'msg':new_msg,'time':str(datetime.datetime.now())[5:-7]}
        write_sms = write()
        continue 

  

def main() :
  t1 = threading.Thread(target=read_history, name="thr-1") # поток чтения
  t1.start()

  sending() # поток записи (основной)

  t1.join() 



if __name__ == "__main__":
    _main = main()

