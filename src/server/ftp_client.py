import ftplib
from typing import List, Tuple
from src.common import setup_logger

class FTPClient:
    def __init__(self, host: str, port: int = 21, timeout: int = 30, encoding: str = 'utf-8'):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.encoding = encoding
        self.ftp = None
        self.isConnected = False
        self.logger = setup_logger("FTPLogger", "logs/server_ftp.log", add_console=True)

    def connect_anonymous(self) -> bool:
        try:
            self.ftp = ftplib.FTP()
            self.ftp.connect(self.host, self.port, self.timeout)
            self.ftp.encoding = self.encoding
            self.ftp.login() # Анонимный вход
            self.isConnected = True
            self.logger.info(f"[FTP] Анонимное подключение к {self.host}:{self.port} успешно")
            return True
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Ошибка анонимного подключения: {e}")
            self.isConnected = False
            return False

    def connect_with_credentials(self, username: str, password: str) -> bool:
        try:
            self.ftp = ftplib.FTP()
            self.ftp.connect(self.host, self.port, self.timeout)
            self.ftp.encoding = self.encoding
            self.ftp.login(username, password)
            self.isConnected = True
            self.logger.info(f"[FTP] Подключение к {self.host}:{self.port} как {username} успешно")
            return True
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Ошибка подключения: {e}")
            self.isConnected = False
            return False

    def disconnect(self) -> None:
        if self.ftp and self.isConnected:
            try:
                self.ftp.quit()
                self.logger.info("[FTP] Соединение закрыто")
            except:
                self.ftp.close()
            finally:
                self.isConnected = False
                self.ftp = None

    def get_file_list(self, path: str = "") -> List[Tuple[str, bool, int]]:
        if not self.isConnected:
            self.logger.warning("[FTP] Ошибка: нет подключения к серверу")
            return []
        try:
            if path:
                self.ftp.cwd(path)
            items = []
            self.ftp.retrlines('LIST', items.append)
            parsed_items = []
            for item in items:
                if not item.strip():
                    continue
                parts = item.split()
                if len(parts) < 9:
                    continue
                is_dir = parts[0].startswith('d')
                name = ' '.join(parts[8:])
                size = int(parts[4]) if not is_dir else 0
                parsed_items.append((name, is_dir, size))
            return parsed_items
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Ошибка получения списка файлов: {e}")
            return []


    def download_file(self, remote_filename, local_path):
        """Скачивает файл с FTP на локальный диск"""
        if not self.isConnected:
            return False
        try:
            with open(local_path, 'wb') as f:
                self.ftp.retrbinary(f"RETR {remote_filename}", f.write)
            self.logger.info(f"[FTP] Скачан: {remote_filename}")
            return True
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Ошибка скачивания: {e}")
            return False

    def upload_file(self, local_path: str, remote_filename: str = None) -> bool:
        """Загружает локальный файл на FTP"""
        if not self.isConnected:
            self.logger.warning("[FTP] Нет подключения для загрузки файла")
            return False
        import os
        remote_filename = remote_filename or os.path.basename(local_path)
        try:
            with open(local_path, "rb") as f:
                self.ftp.storbinary(f"STOR {remote_filename}", f)
            self.logger.info(f"[FTP] Загружен: {remote_filename}")
            return True
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Ошибка загрузки {remote_filename}: {e}")
            return False

    def ensure_dir(self, path: str) -> bool:
        """Создаёт директорию на FTP рекурсивно, если её нет."""
        if not self.isConnected:
            return False
        try:
            old = self.ftp.pwd()
            parts = [p for p in path.split("/") if p]
            current = ""
            for part in parts:
                current += "/" + part
                try:
                    self.ftp.cwd(current)
                except ftplib.error_perm:
                    self.ftp.mkd(current)
                    self.ftp.cwd(current)
            self.ftp.cwd(old)
            return True
        except ftplib.all_errors as e:
            self.logger.error(f"[FTP] Не удалось создать каталог {path}: {e}")
            return False