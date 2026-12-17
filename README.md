# SEVM_lb_5-7
Репозиторий проекта для предмета "Сети электронных вычислительных машин" (3 курс).
Содержит исходный код:
1) сетевого приложения на основе TCP сокетов (Python);
2) сетевого приложения на основе UDP сокетов (Python);
3) реализации FTP-сервера и работы с ним (~~GuildFTPd~~ vsftpd + Python).


## Структура проекта (lb 5):
```text
SEVM_lb_5-7
├── config              # Файлы конфигурации (.ini)
├── legacy              # Файлы старой реализации
├── logs                # Файлы логов (.log)
├── requirements.txt    # Зависимости для проекта
├── run_client.py       # Запуск клиента
├── run_server.py       # Запуск сервера
└── src                 # Исходный код
    ├── client          # Логика и GUI клиента
    ├── common          # Общие модули (логгер, чтение конфигов)
    └── server          # Логика и GUI сервера
```

### Индивидуальное задание (Вариант 6)
Передать на сервер множество чисел. Сервер должен вернуть сумму этих чисел и наименьший делитель этой суммы (кроме 1 и самой суммы). Если делителей нет, вернуть сообщение "сумма простая". Пример: {4,6,8} → сумма = 18, наименьший делитель = 2.


## Структура проекта (lb 6):
```text
SEVM_lb_5-7
├── config             
├── legacy              
├── logs                
├── requirements.txt    
├── run_client.py       
├── run_server.py       
└── src                 
    ├── client          
    │   ├── discovery.py # Реализация UPD для клиента
    │   ├── gui.py
    │   ├── __init__.py
    │   └── network.py
    ├── common          
    └── server          
        ├── discovery.py # Реализация UPD для сервера
        ├── gui.py
        ├── __init__.py
        └── network.py
```


## Структура проекта (lb 7):
```
SEVM_lb_5-7
├── config                    # Файлы конфигурации (.ini)
├── legacy                    # Файлы старых реализаций
├── logs                      # Файлы логов (.log)
│   ├── client.log
│   ├── client_discovery.log
│   ├── server.log
│   ├── server_discovery.log
│   └── server_ftp.log        # Лог FTP-операций
├── uploads                   # Временное хранилище файлов, принятых по TCP
├── requirements.txt          # Зависимости проекта
├── run_client.py             # Запуск клиента
├── run_server.py             # Запуск сервера
└── src                       # Исходный код
    ├── client
    │   ├── __init__.py
    │   ├── discovery.py      # UDP-обнаружение серверов (lab 6)
    │   ├── gui.py            # GUI + отправка файлов по TCP
    │   └── network.py        # ChatClient (TCP) + методы приёма/отправки файлов
    ├── common
    │   ├── __init__.py
    │   ├── config_loader.py
    │   └── logger_setup.py
    └── server
        ├── __init__.py
        ├── discovery.py      # UDP-слушатель (lab 6)
        ├── ftp_client.py     # FTPClient — обёртка над ftplib (lab 7)
        ├── gui.py            # GUI + панель FTP-подключения
        ├── network.py        # ChatServer + приём файлов по TCP и загрузка на FTP
        └── tasks.py          # Индивидуальное задание (вариант 6)
```


### Немного о серверной части и задании (lb 7)

### Индивидуальное задание
Условие: программно реализовать возможность отправки файлов с сохранением в каталоге с именем пользователя. Пользователь должен иметь возможность получать по запросу содержимое своего каталога на FTP-сервере.


### Реализация:
```
    1. При приёме файла сервер создаёт (если нет) каталог /files/<sanitized_username>/ через FTPClient.ensure_dir() и кладёт файл туда.
    Имя каталога санитизируется (_safe_user_dir): пробелы заменяются на _, недопустимые символы — на _.

    2. Клиент по нажатию кнопки «Мои файлы» отправляет на сервер команду LIST|. Сервер отвечает многострочным сообщением SERVER|..., клиент отображает его построчно в области сообщений.

    3. Клиент изолирован от FTP напрямую — вся работа с vsftpd идёт через ChatServer.
```

### Пример работы:

```
Клиент: [СИСТЕМА] Запрос списка файлов отправлен...
Клиент: Содержимое каталога /files/Hostage:
        [FILE] file.txt n байт
        [FILE] report.txt m байт
```



## Подготовка vsftpd (Ubuntu / Debian)

#### 1. Установка и конфигурация:

```shell
sudo apt update
sudo apt install vsftpd
sudo nano /etc/vsftpd.conf
```

#### Ключевые директивы:

```ini
listen=NO
listen_ipv6=YES
anonymous_enable=YES          # для кнопки «Анонимное подключение»
local_enable=YES              # вход под локальным пользователем
write_enable=YES
chroot_local_user=YES
allow_writeable_chroot=YES
pasv_enable=YES
pasv_min_port=50000
pasv_max_port=50100
```

#### 2. Пользователь ftpuser:

```shell
sudo useradd -m -s /bin/bash ftpuser
sudo passwd ftpuser

# домашняя папка должна быть root-владельца (требование chroot)
sudo chown root:root /home/ftpuser
sudo chmod 755 /home/ftpuser

# папка для файлов
sudo mkdir -p /home/ftpuser/files
sudo chown ftpuser:ftpuser /home/ftpuser/files
sudo chmod 755 /home/ftpuser/files
```

#### 3. Брандмауэр и перезапуск:

```shell
sudo ufw allow 21/tcp
sudo ufw allow 50000:50100/tcp
sudo systemctl restart vsftpd
sudo systemctl status vsftpd
```


### Как запустить

1. Убедитесь, что vsftpd запущен и настроен (см. выше).


2. Запустите сервер:

```shell
python run_server.py
```

3. Подключитесь к серверу (IP 127.0.0.1, порт из config/server_config.ini), введите логин.

4. Чтобы отправить файл: «Обзор...» → выбрать файл → «Отправить файл».

5. Чтобы получить список своих файлов: «Мои файлы» — в окне сообщений появится содержимое /files/<username>/.


### Важные нюансы

1. Один FTP-пользователь для всех клиентов. Все подключения к vsftpd идут под ftpuser, но файлы раскладываются по папкам, названным логинами пользователей чата — это даёт изоляцию без создания системных пользователей под каждого.

2. Файлы хранятся дважды — локально в uploads/ (для контроля целостности) и на FTP в /files/<username>/ (для раздачи и просмотра через FileZilla).

3. Кодировка FTP — utf-8, чтобы русские имена файлов корректно отображались и в ftplib, и в vsftpd (для Debian/Ubuntu — по умолчанию).

4. Корректное завершение. Ctrl+C в терминале перехватывается через try/except KeyboardInterrupt в run() и вызывает on_closing(), что останавливает TCP/UDP/FTP и освобождает порты.