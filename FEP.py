"""
Implement main functions
1. Main GUI
function
1. Parameter input, define function create_ Arg_ Input, generate a Frame, and destroy it after input is completed
2. Main Frame, function create_ Main_ Widget
1. The center implements the drawing function
2. Three buttons around to control the overall status (start, pause, end)
3. Calculation button (after pressing "End", enter)
1. Save data locally
2. Choose whether to upload the data to the server for saving
"""
from multiprocessing import freeze_support

freeze_support()
"""
After using the multi process multiprocessing module in Python programs, there is a situation where the process keeps opening when the program is packaged into exe and executed.
I heard this is because of an issue between this module and Windows, which does not occur in Linux
"""

import base64  # For image display
import os
import sys
import threading
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import read_data
import save_in_file
import time
import compute
import multiprocessing
from PIL import ImageTk, Image
from datetime import date
from first_jpg import img as one  # Introduce img variable and assign alias to one
from mid_jpg import img as two  # Introduce img variable and assign alias to two
from func_jpg import img as three  # Introduce img variable and assign alias to three

"""
In order to change the internet connecting setting(The ftp server setting)
You need to use 'ad' as your name and 'master' as your id to enter the program 
"""


class Main_GUI(Frame):
    # GUI
    def __init__(self, master, read_pro):
        super().__init__(master)

        self.master = master

        self.pack()

        # Process for reading
        self.read_process = read_pro
        self.pro_dict = dict()
        # Computational Threads
        self.drawing_threading = None

        # Student ID, Name, Experimental Time
        self.stu_id = StringVar(value='')
        self.stu_name = StringVar(value='')
        self.ex_date = date.today()

        # Stop Flag
        self.end = True

        # timer
        self.time = 0

        # Volume of filtrate (mass * density)
        self.q = [0]

        # dt over dq
        self.ratio = [0]

        # Filtrate quality
        self.mass = [0]

        # Time to record quality
        self.time_point = [0]

        # Define a dictionary to store key value pairs
        self.dicts = {}

        # Define instance properties, save parameters and calculation results
        self.num_frame = StringVar()
        self.num_frame.set('10')  # Number of boards and frames, default to 10

        self.total_filter_area = StringVar()
        self.total_filter_area.set('0.8')  # Total filtering area, default to 0.8 m ^ 2

        self.filter_plate_size = StringVar()
        self.filter_plate_size.set('300x300x10')  # Filter plate size, default to 300x300x10 mm

        self.str_tem = StringVar()
        self.str_tem.set('27.0')  # Initial material temperature, default to 27.0 degrees Celsius

        self.set_pre = StringVar()
        self.set_pre.set('0.05')  # Preset filtration pressure, default to 0.05 MPa

        self.filtrate_density = StringVar()
        self.filtrate_density.set('1')  # Filtrate density, default to 1 kg/m ^ 3

        self.mass_gap = StringVar()
        self.mass_gap.set('1')  # Display/read mass interval, default to 1kg

        self.portx_name = StringVar()
        self.portx_name.set('COM3')  # Default target serial port, default to 'COM3'

        # Enter student ID
        self.id_name_date()

        # Define global variables to detect data
        self.goal_int = 1
        self.last_data = 0
        self.data_time = time.perf_counter()

        # Serial number of multiple experiments
        self.index = 0

    def id_name_date(self):
        """
        This interface is used to input the name and student ID
        """
        self.id_name_Frame = Frame(self)
        self.id_name_Frame.pack()
        self.name_Label = Label(self.id_name_Frame, text='Name')
        self.name_Label.pack()
        self.name_Entry = Entry(self.id_name_Frame, textvariable=self.stu_name)
        self.name_Entry.pack()
        self.id_Label = Label(self.id_name_Frame, text='ID')
        self.id_Label.pack()
        self.id_Entry = Entry(self.id_name_Frame, textvariable=self.stu_id)
        self.id_Entry.pack()
        # confirm button
        self.confirm_name_id_Button = Button(self.id_name_Frame, text='confirm', command=self.confirm_name_id)
        self.confirm_name_id_Button.pack()

        # Put a picture below
        tmp = open('one.png', 'wb')  # Create temporary files
        tmp.write(base64.b64decode(one))  # Decode this one image and write it into a file.
        tmp.close()

        self.image1 = Image.open("one.png")

        # Place images in the GUI
        self.image1 = self.image1.resize((500, 400), Image.ANTIALIAS)
        self.image1 = ImageTk.PhotoImage(self.image1)
        self.png_Label = Label(self.id_name_Frame, image=self.image1)
        self.png_Label.pack()

        # Server connector
        self.connect_server = save_in_file.Connection()

    def administrator_mode(self):
        self.id_name_Frame.pack_forget()
        # Combination of keys triggers administrator mode
        self.administrator_frame = Frame(self)
        self.administrator_frame.pack()

        self.ip = StringVar()
        self.ip.set(os.getenv("FEP_FTP_HOST", ""))
        self.ip_Label = Label(self.administrator_frame, text='server ip')
        self.ip_Label.grid(row=0, column=0)
        self.ip_Entry = Entry(self.administrator_frame, textvariable=self.ip)
        self.ip_Entry.grid(row=0, column=1)

        self.port = StringVar()
        self.port.set(os.getenv("FEP_FTP_PORT", "21"))
        self.port_Label = Label(self.administrator_frame, text='server port')
        self.port_Label.grid(row=1, column=0)
        self.port_Entry = Entry(self.administrator_frame, textvariable=self.port)
        self.port_Entry.grid(row=1, column=1)

        self.user = StringVar()
        self.user.set(os.getenv("FEP_FTP_USER", ""))
        self.user_Label = Label(self.administrator_frame, text='server user')
        self.user_Label.grid(row=2, column=0)
        self.user_Entry = Entry(self.administrator_frame, textvariable=self.user)
        self.user_Entry.grid(row=2, column=1)

        self.password = StringVar()
        self.password.set(os.getenv("FEP_FTP_PASSWORD", ""))
        self.password_Label = Label(self.administrator_frame, text='server password')
        self.password_Label.grid(row=3, column=0)
        self.password_Entry = Entry(self.administrator_frame, textvariable=self.password)
        self.password_Entry.grid(row=3, column=1)

        # confirm button
        self.close_button = Button(self.administrator_frame, text='confirm', command=self.close_administrator_frame)
        self.close_button.grid(row=4, column=0)

    def close_administrator_frame(self):
        try:
            self.connect_server = save_in_file.Connection(ip=self.ip.get(), port=int(self.port.get()),
                                                          user=self.user.get(), password=self.password.get())
        except Exception as e:
            print(e)
            messagebox.showerror(title='Error', message='data type wrong')
            return
        self.administrator_frame.pack_forget()
        self.id_name_Frame.pack()

    def choose_download_upload(self):
        """
        This interface is used to select modes, experiments, or download data
        """
        # Hide previous interface
        self.id_name_Frame.pack_forget()

        # One Label, Two Buttons, One Upload, One Download
        self.pre_menu = Frame(self)
        self.pre_menu.pack()

        # image
        tmp = open('two.png', 'wb')  # Create temporary files
        tmp.write(base64.b64decode(two))  # Decode this tweet image and write it into a file.
        tmp.close()

        self.image2 = Image.open("two.png")
        # Place Picture
        self.image2 = self.image2.resize((300, 250), Image.ANTIALIAS)
        self.image2 = ImageTk.PhotoImage(self.image2)
        self.png_Label = Label(self.pre_menu, image=self.image2)
        self.png_Label.grid(row=0, column=0, columnspan=5)

        # Prompt with Label
        self.c_Label = Label(self.pre_menu, text='choose model')
        self.c_Label.grid(row=1, column=1)
        # Two function buttons
        self.upload_Button = Button(self.pre_menu, text='start experiment', command=self.create_arg_input)
        self.upload_Button.grid(row=2, column=0)
        self.download_Button = Button(self.pre_menu, text='download data', command=self.download_from_server)
        self.download_Button.grid(row=2, column=2)

        # Precautions Font
        title_font = ('Bookman Old Style', 10)
        text_font = ('Bookman Old Style', 8)

        # Create a Label to display considerations
        Label(self.pre_menu, text='\n').grid(row=4, column=0)

        self.ex_waring_title_Label = Label(self.pre_menu, text='Experimental precautions', relief='solid',
                                           font=title_font)
        self.ex_waring_title_Label.grid(row=5, column=0, columnspan=2, sticky=E)
        self.ex_waring_things_Label = Label(self.pre_menu,
                                            text='1)The operating pressure should not be too high, and the pressure should be kept constant\n during the filtration and washing stages\n'
                                                 '2)The filter cloth must be soaked thoroughly, and the filter cloth holes should be \naligned with the positioning holes during installation\n'
                                                 '3)The opening and closing of filter plates, filter frames, and pipeline valves should \nbe correct to avoid misoperation\n'
                                                 '4)Before the experiment, it is necessary to carefully write a preview report. \nAfter entering the laboratory,\n'
                                                 'one should first familiarize themselves with the environment and layout of the laboratory,'
                                                 '\nunderstand the location of various facilities, and count the instruments\n'
                                                 '5)The sealing gasket between the filter plate and the frame should be placed correctly,\n'
                                                 'and the filtrate inlet and outlet of the filter plate and frame should be aligned. \n'
                                                 'Press the filtering equipment tightly with a crank to prevent leakage',
                                            relief='groove',
                                            font=text_font, justify='left')
        self.ex_waring_things_Label.grid(row=6, column=0, columnspan=4, sticky=NSEW)

    def create_arg_input(self):
        """
        This interface is used to input the corresponding experimental parameters
        """
        # Hide Mode Selection
        self.pre_menu.pack_forget()
        # 1. Parameter input, define function create_ Arg_ Input, generate a Frame, and hide it after input
        # Generate Frame
        self.args_input = Frame(self)
        self.args_input.pack()
        # 9 parameter settings, each assigned with a Label and an Entry (for input), and a Label (unit)

        # Number of boards and frames
        self.num_frame_Label = Label(self.args_input, text='Number of frames')
        self.num_frame_Label.grid(row=0, column=0)
        self.num_frame_Entry = Entry(self.args_input, textvariable=self.num_frame)
        self.num_frame_Entry.grid(row=0, column=1)
        self.num_frame_Label2 = Label(self.args_input, text='plate')
        self.num_frame_Label2.grid(row=0, column=2)

        # Total filtration area
        self.total_filter_area_Label = Label(self.args_input, text='Total filtration area')
        self.total_filter_area_Label.grid(row=1, column=0)
        self.total_filter_area_Entry = Entry(self.args_input, textvariable=self.total_filter_area)
        self.total_filter_area_Entry.grid(row=1, column=1)
        self.total_filter_area_Label2 = Label(self.args_input, text='m^2')
        self.total_filter_area_Label2.grid(row=1, column=2)

        # Filter plate size
        self.filter_plate_size_Label = Label(self.args_input, text='Filter plate sizes')
        self.filter_plate_size_Label.grid(row=2, column=0)
        self.filter_plate_size_Entry = Entry(self.args_input, textvariable=self.filter_plate_size)
        self.filter_plate_size_Entry.grid(row=2, column=1)
        self.filter_plate_size_Label2 = Label(self.args_input, text='mm')
        self.filter_plate_size_Label2.grid(row=2, column=2)

        # Initial material temperature
        self.avg_tem_Label = Label(self.args_input, text='Initial material temperature')
        self.avg_tem_Label.grid(row=3, column=0)
        self.avg_tem_Label_Entry = Entry(self.args_input, textvariable=self.str_tem)
        self.avg_tem_Label_Entry.grid(row=3, column=1)
        self.avg_tem_Label_Label2 = Label(self.args_input, text='oC')
        self.avg_tem_Label_Label2.grid(row=3, column=2)

        # Preset filtration pressure
        self.set_pre_Label = Label(self.args_input, text='Preset filtration pressure')
        self.set_pre_Label.grid(row=4, column=0)
        self.set_pre_Entry = Entry(self.args_input, textvariable=self.set_pre)
        self.set_pre_Entry.grid(row=4, column=1)
        self.set_pre_Label2 = Label(self.args_input, text='MPa')
        self.set_pre_Label2.grid(row=4, column=2)

        # filtrate density
        self.filtrate_density_Label = Label(self.args_input, text='Filtrate density')
        self.filtrate_density_Label.grid(row=5, column=0)
        self.filtrate_density_Entry = Entry(self.args_input, textvariable=self.filtrate_density)
        self.filtrate_density_Entry.grid(row=5, column=1)
        self.filtrate_density_Label2 = Label(self.args_input, text='kg/m^3')
        self.filtrate_density_Label2.grid(row=5, column=2)

        # Read Interval
        self.mass_gap_Label = Label(self.args_input, text='Data reading interval')
        self.mass_gap_Label.grid(row=6, column=0)
        self.mass_gap_Label_Entry = Entry(self.args_input, textvariable=self.mass_gap)
        self.mass_gap_Label_Entry.grid(row=6, column=1)
        self.mass_gap_Label2 = Label(self.args_input, text='kg')
        self.mass_gap_Label2.grid(row=6, column=2)

        # Target serial port
        self.portx_name_Label = Label(self.args_input, text='Target serial port')
        self.portx_name_Label.grid(row=7, column=0)
        self.portx_name_Entry = Entry(self.args_input, textvariable=self.portx_name)
        self.portx_name_Entry.grid(row=7, column=1)

        # connect button
        self.connect_button = Button(self.args_input, text='connect', command=self.connect)
        self.connect_button.grid(row=11, column=0)

        # RETURN
        self.back_button = Button(self.args_input, text='return', command=self.return_to_model_choose)
        self.back_button.grid(row=11, column=1)

    def create_main_widget(self):
        """
        This interface is the experimental subject used for recording observation data
        """
        self.main_Frame = Frame(self)
        self.main_Frame.pack()

        # Show formula image
        tmp = open('three.png', 'wb')  # Create temporary files
        tmp.write(base64.b64decode(three))  # Decode this three image and write it into a file.
        tmp.close()

        self.image3 = Image.open("three.png")
        # Place Picture
        self.image3 = self.image3.resize((300, 125), Image.ANTIALIAS)
        self.image3 = ImageTk.PhotoImage(self.image3)
        self.png_Label3 = Label(self.main_Frame, image=self.image3)
        self.png_Label3.grid(row=0, column=1)

        # Components in the main frame
        # Start Experiment Button
        self.start_button = Button(self.main_Frame, text='start', command=self.start)
        self.start_button.grid(row=3, column=0)
        # Return to previous level button
        self.return_button = Button(self.main_Frame, text='return', command=self.return_to_args_input)
        self.return_button.grid(row=3, column=2)
        # End Experiment Button
        self.stop_button = Button(self.main_Frame, text='end experiment', command=self.stop)

        # Establish data tables for visualizing data records
        self.table = ttk.Treeview(master=self.main_Frame, columns=('mass', 'time'), show="headings",
                                  displaycolumns="#all")
        self.table.grid(row=5, column=0, rowspan=3, columnspan=3)
        self.table.heading('mass', text="mass", anchor=W)
        self.table.heading('time', text="time", anchor=W)

    def download_from_server(self):
        """
        This interface is used to download past experimental data
        """
        # Connect to server
        if self.connect_server.start_connect() is False:
            messagebox.showerror(title='Error', message='Failed to connect to the server, please try again!')
            return
        # Hide Mode Selection
        self.pre_menu.pack_forget()
        # Download interface

        self.download_frame = Frame(self)
        self.download_frame.pack()

        # A Label description, a Listbox to display all files, and a Button to confirm
        self.info_Label = Label(self.download_frame, text='choose file to download:')
        self.info_Label.pack()

        # Define StringVar storage selection
        name = StringVar()
        # Obtain all file names through connection
        name.set(self.connect_server.get_list_name())
        self.file_List = Listbox(self.download_frame, listvariable=name)
        self.file_List.pack()

        self.start_download_Button = Button(self.download_frame, text='start download',
                                            command=lambda: self.connect_server.download_from_server(
                                                self.file_List.get(self.file_List.curselection()[0])))
        self.start_download_Button.pack()

        # RETURN
        self.return_to_choose = Button(self.download_frame, text='return',
                                       command=self.return_to_model_choose_from_server)
        self.return_to_choose.pack()

    # function

    def confirm_name_id(self):
        """
        This method is used to confirm whether the name and student ID are entered correctly
        """
        if self.stu_id.get() == '' or self.stu_name.get() == '':
            # Student ID, one of the names is blank
            messagebox.showerror(title='Error', message='Student ID or name cannot be empty!!!')
            return
        ret = messagebox.askquestion(title='confirmation prompt',
                                     message='Student ID:%s\nName:%s\nPlease confirm the student ID and name!' % (
                                         # Confirm again if the input is correct
                                         self.stu_id.get(), self.stu_name.get()))
        if ret == 'yes':
            if self.stu_name.get() == 'ad' and self.stu_id.get() == 'master':
                self.administrator_mode()
            else:
                self.choose_download_upload()

    def return_to_model_choose(self):
        """
        This method is used to return to the mode selection interface
        """
        # After clicking, confirm with the user whether to return
        ret = messagebox.askquestion(title='Return Warning',
                                     message='Are you sure to return? (Data will not be saved after returning)')
        if ret == 'yes':
            self.args_input.pack_forget()
            self.pre_menu.pack()

    def connect(self):
        # Start connecting the com
        state = read_process.connect(name=self.portx_name.get())

        if state == 1:
            # Success
            messagebox.showinfo(title='Message', message=self.portx_name.get() + ' connect successfully')

            # Hide the connection button
            self.connect_button.grid_forget()

            # Show the confirm button
            self.confirm_button = Button(self.args_input, text='Confirm', command=self.confirm)
            self.confirm_button.grid(row=11, column=0)

        else:
            # Error
            messagebox.showerror(title='Error',
                                 message=self.portx_name.get() + '. Fail to construct a connection, please retry')

    def confirm(self):
        """
        This method is used to enter the experimental subject
        """
        # Hide parameter input and enter the main component
        if True:
            # GUI for hidden parameter input
            self.args_input.pack_forget()
            self.confirm_button.grid_forget()
            self.connect_button.grid(row=11, column=0)
            self.create_main_widget()

    def start(self):
        """
        This method is used to start reading data
        """
        # Hide start and return buttons
        self.start_button.grid_forget()
        self.return_button.grid_forget()

        # The end button appears after the start
        self.stop_button.grid(row=3, column=0, columnspan=3)

        # Start timing
        self.start_time = time.perf_counter()

        # Functions read during startup process
        self.read_process.start_to_read(name=self.portx_name.get())

        # Start the thread for recording data
        self.drawing_threading = threading.Thread(target=self.draw)
        self.drawing_threading.daemon = True
        self.end = False
        self.drawing_threading.start()

    def filter_data(self, data_time, new_data):
        """
        This method is used to determine whether the read data is compliant
        """
        if new_data < self.last_data:
            # If the new data is smaller than the recorded data, return True
            return True

        if abs(new_data - self.goal_int) < abs(self.last_data - self.goal_int):
            # If the difference between the new data and the target integer is less than the difference between the
            # recorded data and the integer, change the recorded data and return True
            self.last_data = new_data
            self.data_time = data_time
            return True

        elif abs(new_data - self.goal_int) > abs(self.last_data - self.goal_int):
            # If the difference between the new data and the target integer is greater than the difference between the recorded data and the integer, stop searching for data about this integer, make the target integer+the target, and return False
            self.goal_int = self.goal_int + float(self.mass_gap_Label_Entry.get())
            return False
        # In other cases, continue reading and return True
        return True

    def compute_data(self):
        """
        This method is used to convert the read weight data into volume and proportion data
        """
        index = 10000
        for i in range(1, len(self.mass)):
            if self.mass[i] <= 3:
                # For data weighing less than or equal to 3kg, round it off
                pass
            else:
                index = min(index, i)  # Record the first data used
            self.q.append((self.mass[i] / float(self.filtrate_density.get())) / float(self.total_filter_area.get()))
            self.ratio.append((self.time_point[i] - self.time_point[i - 1]) / (self.q[i] - self.q[i - 1]))
        # Returns the index of the first data to start reading
        return index

    def draw(self):
        """
        This method is used for storing data and visualizing output
        """
        self.insert_vale_into_table((0, 0))  # At the beginning
        # Drawing based on parameters
        # Obtaining Scale Data
        while not self.end:
            data = float(read_process.dict['data'])  # Received data
            # Determine whether the data is compliant
            judge = self.filter_data(data_time=time.perf_counter(), new_data=data)
            if judge:
                # Continue searching for the next one
                continue
            elif abs(self.last_data - self.mass[-1]) < 1e-10:
                # The difference between the two data is too small, discard and search for the next one
                continue
            elif not judge:
                # Find the closest data point to the target integer in
                current_data = self.last_data
                # Save calculated values
                self.mass.append(current_data)
                # Insert data into a table
                mid_time = self.data_time - self.start_time
                self.time_point.append(mid_time)
                self.insert_vale_into_table(('%.3f' % current_data,
                                             '%.3f' % mid_time))

    def insert_vale_into_table(self, value):
        """
        This method is used to insert data into a table
        """
        self.table.insert('', END, values=value)

    def stop(self):
        """
        This method is used to end reading data
        """
        # End the thread recording data and stop adding new data
        self.end = True
        # End read process
        self.read_process.end_read()
        # Hide the end button and two buttons will appear to save to local or upload to the server
        self.stop_button.grid_forget()

        # Calculating time consumption
        self.stop_time = time.perf_counter()
        self.time = self.stop_time - self.start_time

        # Choose Save As
        # Saving in Local Button
        self.save_computer_button = Button(self.main_Frame, text='save in local', command=self.choose_local)
        self.save_computer_button.grid(row=3, column=0)
        # Upload Server Button
        self.save_in_server_button = Button(self.main_Frame, text='save in server', command=self.choose_online)
        self.save_in_server_button.grid(row=3, column=1)

        # Exit and return to main menu button
        # Return Button
        self.back_button = Button(self.main_Frame, text='return', command=self.return_end_to_arg_input)
        self.back_button.grid(row=4, column=0)
        # Exit Button
        self.exit_button = Button(self.main_Frame, text='exit', command=self.exit_main)
        self.exit_button.grid(row=4, column=1)

        try:
            # Using the compute module to complete splicing
            index = self.compute_data()
            result_func = compute.Fitting_process(x=self.q[index::], y=self.ratio[index::])
            result_func.get_figure()
            # Generate experimental report data
            self.generate_dict(self.time)
            self.data = compute.combine(par_dict=self.dicts, m=self.mass, t=self.time_point,
                                        func=result_func.return_func(),
                                        stu_name=self.stu_name.get(), stu_id=self.stu_id.get(), date=self.ex_date)
        except Exception as e:
            print(e)
            answer = messagebox.askquestion(title='error', message='Failed to compute the data, please try again!')
            while answer == 'yes':
                try:
                    index = self.compute_data()
                    result_func = compute.Fitting_process(x=self.q[index::], y=self.ratio[index::])
                    result_func.get_figure()
                    # Generate experimental report data
                    self.generate_dict(self.time)
                    self.data = compute.combine(par_dict=self.dicts, m=self.mass, t=self.time_point,
                                                func=result_func.return_func(),
                                                stu_name=self.stu_name.get(), stu_id=self.stu_id.get(),
                                                date=self.ex_date)
                except Exception as e:
                    print(e)
                    answer = messagebox.askquestion(title='error',
                                                    message='Failed to compute the data, please try again!')

    def generate_dict(self, de_time):
        """
        This method is used to generate experimental parameters and time-consuming data
        """
        self.dicts['Number of Frames'] = self.num_frame_Entry.get() + 'plate'
        self.dicts['Total Filter Area'] = self.total_filter_area_Entry.get() + 'm^2'
        self.dicts['Filter Plate Size'] = self.filter_plate_size_Entry.get() + 'mm'
        self.dicts['Initial material temperature'] = self.avg_tem_Label_Entry.get() + 'degree'
        self.dicts['Preset filtration pressure'] = self.set_pre_Entry.get() + 'MPa'
        self.dicts['Filtrate density'] = self.filtrate_density_Entry.get() + 'kg/m^3'
        self.dicts['Data reading interval'] = self.mass_gap_Label_Entry.get() + 'kg'
        self.dicts['Total time'] = str(de_time) + 's'

    def return_end_to_arg_input(self):
        """
        This method is used to return to the input of experimental parameters from the end of the experiment
        """
        ret = messagebox.askquestion(title='Return Warning',
                                     message='Are you sure to return? (Data will not be saved after returning)')
        if ret == 'yes':
            # Initialized Data
            self.end = True
            self.time = 0
            self.q = [0]
            self.ratio = [0]
            self.mass = [0]
            self.time_point = [0]
            self.dicts = {}
            self.goal_int = 1
            self.last_data = 0
            self.data_time = time.perf_counter()
            self.index = self.index + 1
            reset_process(self.pro_dict)

            self.main_Frame.pack_forget()
            self.args_input.pack()

    def exit_main(self):
        """
        This method is used to exit the program
        """
        ret = messagebox.askquestion(title='Exit Warning',
                                     message='Are you sure to exit? (Data will not be saved after exiting)')
        if ret == 'yes':
            sys.exit()

    def choose_local(self):
        """
        This method is used to save in local
        """
        # After triggering, temporarily disable the save, return, and exit buttons
        self.save_computer_button.config(state='disabled')
        self.save_in_server_button.config(state='disabled')
        self.return_button.config(state='disabled')
        self.exit_button.config(state='disabled')

        try:
            # 1. If it is scb, save it locally
            save_in_file.save_in_computer(self.data, name=self.stu_id.get() + self.stu_name.get() + '_%d' % self.index)
        finally:
            # After saving, reactivate the button
            self.save_computer_button.config(state='normal')
            self.save_in_server_button.config(state='normal')
            self.return_button.config(state='normal')
            self.exit_button.config(state='normal')

    def choose_online(self):
        """
        This method is used to save in server
        """
        # After triggering, temporarily disable the save, return, and exit buttons
        self.save_computer_button.config(state='disabled')
        self.save_in_server_button.config(state='disabled')
        self.return_button.config(state='disabled')
        self.exit_button.config(state='disabled')

        try:
            # 2.If it is Sisb, upload to the server
            if self.connect_server.start_connect() is False:
                messagebox.showerror(title='error', message='Failed to connect to the server, please try again!')
                return
            self.connect_server.save_in_server(self.data,
                                               name=self.stu_id.get() + self.stu_name.get() + str(
                                                   self.ex_date) + '_%d' % self.index)
        finally:
            # After saving, reactivate the button
            self.save_computer_button.config(state='normal')
            self.save_in_server_button.config(state='normal')
            self.return_button.config(state='normal')
            self.exit_button.config(state='normal')

    def return_to_model_choose_from_server(self):
        """
        This method is used to return to the experimental mode selection
        """
        # Return to Selection Menu
        # 1. Return, display prompt, confirm and return
        ret = messagebox.askquestion(title='Return Warning',
                                     message='Are you sure to return? (Data will not be saved after returning)')
        if ret == 'yes':
            self.download_frame.pack_forget()
            self.pre_menu.pack()

    def return_to_args_input(self):
        """
        This method is used to return experimental parameter input
        """
        # Display prompt, confirm and return
        ret = messagebox.askquestion(title='Return Warning',
                                     message='Are you sure to return? (Data will not be saved after returning)')
        if ret == 'yes':
            self.main_Frame.pack_forget()
            self.args_input.pack()


def reset_process(dicts):
    # Serial port reading status
    dicts['state'] = False
    # Serial port operation status
    dicts['running_state'] = True
    # Serial port name
    dicts['port_name'] = 'COM3'
    # Unprocessed data
    dicts['raw_data'] = ''
    # Processed data
    dicts['data'] = 0


if __name__ == '__main__':
    # Define a manager for interprocess communication
    manager = multiprocessing.Manager()
    a_lock = manager.Lock()
    dicts = manager.dict()
    # Serial port reading status
    dicts['state'] = False
    # Serial port operation status
    dicts['running_state'] = False
    # Serial port name
    dicts['port_name'] = 'COM3'
    # Unprocessed data
    dicts['raw_data'] = ''
    # Processed data
    dicts['data'] = 0

    # Read Process
    read_process = read_data.Read_Serial(dict=dicts, lock=a_lock)
    # Read Process
    read_process.start()

    # Open the main GUI
    root = Tk()
    root.geometry('500x510+400+220')
    root.title('Plate-frame filtration experimental platform')
    main = Main_GUI(master=root, read_pro=read_process)
    root.mainloop()
    main.connect_server.disconnect()
    try:
        # Delete temporary images generated during program operation
        if os.path.exists('one.png'):
            os.remove('one.png')  # You can delete this temporary image after use
    except Exception as e:
        print(e)
    try:
        if os.path.exists('two.png'):
            os.remove('two.png')
    except Exception as e:
        print(e)
    try:
        if os.path.exists('three.png'):
            os.remove('three.png')
    except Exception as e:
        print(e)
    try:
        if os.path.exists('data.png'):
            os.remove('data.png')
    except Exception as e:
        print(e)
    try:
        read_process.end_read()
        sys.exit()
    except Exception as e:
        print(e)
