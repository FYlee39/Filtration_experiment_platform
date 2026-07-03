"""
Save Module
"""
import shutil
import time
import os
from os import makedirs
from os.path import exists
from ftplib import FTP
from tkinter import messagebox
import turn_zip


class Connection(object):
    """
    Class used to establish a connection with the server
    """
    def __init__(self, ip=None, port=None, user=None, password=None):
        self.ip = ip or os.getenv("FEP_FTP_HOST", "")
        self.port = int(port or os.getenv("FEP_FTP_PORT", "21"))
        self.user_name = user or os.getenv("FEP_FTP_USER", "")
        self.password = password or os.getenv("FEP_FTP_PASSWORD", "")
        self.ftp = FTP()
        self.index = False  # Record connection status

    def start_connect(self):
        """
        This method is used to connect to an FTP server
        """
        # If there is no connection now, proceed with the connection
        if not self.index:
            try:
                if not all([self.ip, self.user_name, self.password]):
                    raise ValueError(
                        "FTP host, user, and password are required. "
                        "Set FEP_FTP_HOST, FEP_FTP_USER, and FEP_FTP_PASSWORD or enter them in administrator mode."
                    )
                self.ftp.set_debuglevel(0)  # Do not output error messages
                self.ftp.connect(host=self.ip, port=self.port)
                # login
                self.ftp.login(user=self.user_name, passwd=self.password)
                self.index = True
                return True

            except Exception as e:
                print(e)
                return False
        else:
            pass

    def get_list_name(self):
        """
        This method is used to obtain a list of all files on the server
        """

        try:
            # Display all files and save them to a list
            file_list = self.ftp.nlst()
            for system_entry in ('.', 'index.php', '..'):
                if system_entry in file_list:
                    file_list.remove(system_entry)
            # Remove system files
            i = 0
            while i < len(file_list):
                if file_list[i][-3:].lower() != 'zip':
                    file_list.remove(file_list[i])
                    i -= 1
                i += 1
            return file_list

        except Exception as e:
            self.index = False
            print(e)
            # Terminate file transfer if any exceptions occur
            self.ftp.abort()

    def save_in_server(self, data, name, png_path='data.png'):
        """
        This method is used for uploading servers
        """

        try:
            # Create files locally and compress them
            # Create local directory
            folder = '%s' % name
            if not exists(folder):
                makedirs(folder)
            # Upload files
            try:
                with open(folder + '\\report.csv', 'wb') as file:
                    file.write(data)

                with open(folder + '\\figure.png', 'wb') as file:
                    with open(png_path, 'rb') as png_file:
                        file.write(png_file.read())

                # compressed file
                zipname = None
                zipname = turn_zip.compress_file(folder)

                with open(zipname, 'rb') as file:
                    cmd = 'STOR /%s' % zipname
                    try:
                        self.ftp.storbinary(cmd, file)
                        messagebox.showinfo(title='Upload Status', message='Upload successful')
                    except Exception as e:
                        messagebox.showinfo(title='Upload Status', message='Upload failed')
                        print(e)
            finally:
                # Delete intermediate files
                try:
                    if exists(folder):
                        shutil.rmtree(folder)

                    if zipname and exists(zipname):
                        os.remove(zipname)
                except Exception as e:
                    print(e)
        except Exception as e:
            print(e)
            # Terminate file transfer if any exceptions occur
            self.ftp.abort()

    def download_from_server(self, name):
        """
        This method is used to download experimental data
        """
        try:
            # Download files
            with open(name, 'wb') as file:
                # Receive compressed files from the server and write them to the local compressed file
                self.ftp.retrbinary('RETR %s' % name, file.write)
            messagebox.showinfo(title='Download successful', message='%s Download successful' % name)

        except Exception as e:
            print(e)
            # Terminate file transfer if any exceptions occur
            self.ftp.abort()

    def disconnect(self):
        """
        This method is used to disconnect the server
        """
        try:
            self.ftp.quit()
            self.index = False
            return True
        except Exception as e:
            self.index = False
            print(e)
            return False


def save_in_computer(data, name):
    """
    This method is used to save locally
    """
    try:
        # Create local directory
        # get current time
        t = time.localtime()
        day = t.tm_mday
        hour = t.tm_hour
        mini = t.tm_min
        second = t.tm_sec
        folder = '%s_%s_%s_%s_%s' % (name, day, hour, mini, second)
        makedirs(folder)

        with open(folder + '\\%s.csv' % name, 'wb') as file:
            file.write(data)  # Save experimental report

        with open(folder + '\\figure.png', 'wb') as file:
            with open('data.png', 'rb') as png_file:

                file.write(png_file.read())  # Save experimental images

        messagebox.showinfo(title='Save Status', message='Successfully saved locally')
    except Exception as e:
        print(e)
        messagebox.showinfo(title='Save Status', message='Local save failed')

