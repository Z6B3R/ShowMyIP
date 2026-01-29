import PIL, psutil, socket, ipaddress, os, sys, msvcrt
import tkinter as tk 
from PIL import Image, ImageDraw
from pystray import Icon as icon,  Menu as menu, MenuItem as item
from tkinter import messagebox

#Скрыть окно пустое окно tk в win7
root = tk.Tk()
root.withdraw()

#Только одна копия
lock_file = os.path.join(os.getenv('TEMP'), 'tray_ip.lock')
try:
    lock_fd = open(lock_file, 'w')
    msvcrt.locking(lock_fd.fileno(), msvcrt.LK_NBLCK, 1)
except OSError:
    # Другая копия уже запущена
    sys.exit(0)

#Проверка линка
def check_link():
    net_stats = psutil.net_if_stats()
    for stats_name, stats_data in net_stats.items():
        if stats_data.isup == True and stats_name in ('Ethernet', 'Подключение по локальной сети', 'Local Area Connection'):
            return stats_name
    return None

#Если линк есть, то проверка адреса
def get_ip():
    nic_name = check_link()
    if nic_name is None:
        return None
    net_adrs = psutil.net_if_addrs()
    for adrs_name, adrs_list in net_adrs.items():
        if adrs_name == nic_name:
            for adrs_data in adrs_list:
                if (
                    adrs_data.family == socket.AF_INET
                    and ipaddress.ip_address(adrs_data.address).is_private
                    and not ipaddress.ip_address(adrs_data.address).is_loopback
                    and not ipaddress.ip_address(adrs_data.address).is_link_local
                    ):
                    return adrs_data.address       
    return None

#Рисует изображение для иконки трея
def tray_image(size = 64, color = 'white'):
    image = Image.new('RGB', (size, size), (0,0,0,0))
    dc = ImageDraw.Draw(image)
    dc.ellipse((0, 0, size, size), fill='white', outline='black', width=10)
    return image

#Вывод сообщения
def message():
    ip = get_ip()
    if ip is not None:
        messagebox.showinfo(title='Адрес', message=f'IP-адрес: {ip}')
    else:
        messagebox.showinfo(title='Адрес', message=f'Не удалось обнаружить IP-адрес')
        
#Меню и запуск процесса
tray_icon = icon('IP', tray_image(), title='IP', menu=menu(item('Посмотреть IP', message)))
tray_icon.run() 
