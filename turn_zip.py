from zipfile import ZipFile
import os


def compress_file(dirname):
    """
    This method is used to compress files
    """
    zipname = dirname + '.zip'
    with ZipFile(zipname, 'w') as file:
        for root, dirs, files in os.walk(dirname):
            for single_file in files:
                if single_file != zipname:
                    filepath = os.path.join(root, single_file)
                    file.write(filepath)
    # Return compressed file name
    return zipname


def un_zip(file_name):
    """
    This method is used to extract files
    """
    with ZipFile(file_name, 'r') as file:
        os.mkdir(file_name)
        for names in file.namelist():
            file.extract(names)
    # Return the extracted file name
    return file_name[: -4]


if __name__ == '__main__':
    compress_file('123')
    un_zip('123')
