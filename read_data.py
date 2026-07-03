"""
Read the data module of the scale
"""
import time
import re
import multiprocessing

try:
    import serial
except ImportError:
    serial = None


def parse_serial_mass(raw_data):
    """
    Parse signed mass output from the serial scale.

    Expected examples include bytes such as b'+ 12.34' or strings such as
    '-0.50'. Returns 0.0 when no signed decimal value is present.
    """
    if not raw_data:
        return 0.0

    if isinstance(raw_data, bytes):
        text = raw_data.decode(errors="ignore")
    else:
        text = str(raw_data)

    result = re.search(r'([+-])\s*(\d+(?:\.\d*)?|\.\d+)', text)
    if not result:
        return 0.0

    sign, value = result.groups()
    value = float(value)
    return value if sign == '+' else -value


class Read_Serial(multiprocessing.Process):
    """Customize process classes to dynamically read data from scales"""

    def __init__(self, dict, lock):
        self.dict = dict
        self.lock = lock
        super().__init__()
        # Process Guardian
        self.daemon = True
        # Define serial port classes
        self.ser = None
        # Define the name of the serial port to connect to, default to 'COM3'
        self.portx_name = self.dict['port_name']
        # Define the maximum number of connection attempts, default to 10
        self.max_try_times = 10
        # Define the read time interval, default to 0.2 seconds
        self.time_interval = 0.2
        # Define the baud rate, default to 9600 seconds
        self.bps = 9600

    def reset_com(self):
        """
        This method is used to reset the serial port of the connection
        """
        self.portx_name = self.dict['port_name']

    def connect(self, name=None, close=True):
        """
        This method is used to connect serial ports
        """
        # Define the name of the serial port to connect to, default to 'COM3'
        # Define the method used to connect to the serial port. Returning 1 indicates successful connection, and returning 0 indicates failed connection
        for index in range(1, self.max_try_times):
            bps = self.bps  # BAUD
            timex = 5  # Maximum connection time
            try:
                if serial is None:
                    raise RuntimeError("pyserial is not installed. Install it with 'pip install pyserial'.")
                self.ser = serial.Serial(self.dict['port_name'] if name == None else name, bps, timeout=timex, parity='N', stopbits=1)
            except Exception as e:
                print('connect failed', e)
                continue
            if self.ser.isOpen():
                print('Successfully connected')
            if close:
                self.ser.close()
                self.ser = None
            else:
                pass
            return 1

        return 0

    def run(self):
        """
        This method is used to read and process data
        """
        while True:
            if self.dict['running_state']:
                # When the running status is True, start running the process
                try:
                    # Clear the buffer of the serial port and read the latest data
                    self.ser.flushInput()
                    # Store to raw_ In data
                    self.dict['raw_data'] = self.ser.readline()
                    # Processing raw data
                    self.change_data()
                except Exception as e:
                    print(e)
                    # When the serial port reading status is True, connect when turned on
                    self.connect(close=False)
            else:
                try:
                    self.ser.close()
                except Exception as e:
                    pass
                time.sleep(1)

    def start_to_read(self, name):
        """
        This method is used to determine the start of reading data
        """
        self.dict['state'] = True
        self.dict['port_name'] = name
        self.reset_com()
        self.dict['running_state'] = True

    def change_data(self):
        """
        This method is used to process the obtained raw_ Data
        """
        try:
            self.dict['data'] = parse_serial_mass(self.dict['raw_data'])

        except Exception as e:
            print(e)

    def end_read(self):
        """
        This method is used to end the process
        """
        self.dict['running_state'] = False


if __name__ == '__main__':
    manager = multiprocessing.Manager()
    a_lock = manager.Lock()
    dict = manager.dict()
    dict['state'] = False
    dict['running_state'] = True
    dict['port_name'] = 'COM3'
    dict['raw_data'] = ''
    dict['data'] = 0

    test_read = Read_Serial(dict=dict, lock=a_lock)
    test_read.start()
    test_read.start_to_read('COM3')

    while True:
        time.sleep(0.5)
        print(dict['data'])
