"""
Module for calculating results
"""
import matplotlib.pyplot as mp
import numpy as np


def maximum_likelihood_estimation(x, y):
    """
    Calculate parameters using MLE
    """
    if len(x) != len(y):
        raise ValueError("x and y must contain the same number of observations.")
    if len(x) < 2:
        raise ValueError("At least two observations are required for linear fitting.")

    x_train = np.array(x).reshape((len(x), 1))
    mid = np.ones((len(x), 1))
    x_train = np.hstack((x_train, mid))
    y_train = np.array(y).reshape((len(y), 1))
    theta = np.linalg.lstsq(x_train, y_train, rcond=None)[0]
    # for test
    x_test = np.linspace(x_train[:, 0].min(), x_train[:, 0].max(), 100).reshape(100, 1)
    mid = np.ones((len(x_test), 1))
    x_test = np.hstack((x_test, mid))
    y_test = np.dot(x_test, theta)
    return theta, x_test[:, 0], y_test


def combine(par_dict, m, t, func, stu_name, stu_id, date):
    """
    This method is used to concatenate and save experimental information
    """

    result = 'Plate-frame filtration experiment\nName: %s\nStudent id: %s\nData(Y-M-D): %s\n\n' % (stu_name, stu_id, date)
    # Traversal dictionary
    for key in par_dict:
        line = '%s: %s\n' % (key, par_dict[key])
        result += line

    result += '\n\n'

    result += func

    result += '\n\n'

    result += 'Filtrate mass(kg),time(s)\n\n'

    for i in range(len(m)):
        line = '%.3f,%.3f\n' % (m[i], t[i])
        result += line

    return result.encode('gbk')


class Fitting_process(object):
    """Implementing linear fitting with custom classes"""

    def __init__(self, x, y):
        # Returned equation
        self.func = ''
        self.x = x
        self.y = y
        self.theta = 0

    def get_figure(self):
        """
        This method is used for drawing
        """
        self.theta, x_test, y_test = maximum_likelihood_estimation(self.x, self.y)
        # y = t0 * x + t1
        self.func = 'y = (%f) * x + (%f)' % (self.theta[0], self.theta[1])
        # Simple drawing display
        mp.figure('Plate and Frame Filtering Experiment')
        mp.grid(linestyle=':')
        mp.scatter(self.x, self.y, color="blue")
        mp.plot(x_test, y_test, color="red")
        mp.xlabel('q')
        mp.ylabel('dt/dq')
        mp.savefig('data.png')
        mp.ioff()
        mp.show()

    def return_figure_path(self):
        # Return to image save path
        return 'data.png'

    def return_func(self):
        # Return equation
        return self.func


"""
if __name__ == '__main__':
    X = [12.46, 0.25, 5.22, 11.3, 6.81, 4.59, 0.66, 14.53, 15.49, 14.43,
         2.19, 1.35, 10.02, 12.93, 5.93, 2.92, 12.81, 4.88, 13.11, 5.8]
    Y = [29.01, 4.7, 22.33, 24.99, 18.85, 14.89, 10.58, 36.84, 42.36, 39.73,
         11.92, 7.45, 22.9, 36.62, 16.04, 16.56, 31.55, 20.04, 35.26, 23.59]

    test = Fitting_process(X, Y)
    test.get_figure()
    print(test.return_func())
"""
