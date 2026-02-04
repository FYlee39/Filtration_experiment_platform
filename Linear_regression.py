"""
Linear regression module
"""
import numpy as np


def maximum_likelihood_estimation(x, y):
    """
    use MLE to get the linear model
    """
    x_train = np.array(x).reshape((len(x), 1))
    mid = np.ones((len(x), 1))
    x_train = np.hstack((x_train, mid))
    y_train = np.array(y).reshape((len(y), 1))
    theta = np.dot(np.dot(np.linalg.inv(np.dot(x_train.T, x_train)), x_train.T),  y_train)
    # for test
    x_test = np.linspace(x[0], x[-1], 100).reshape(100, 1)
    mid = np.ones((len(x_test), 1))
    x_test = np.hstack((x_test, mid))
    y_test = np.dot(x_test, theta)
    return theta, x_test, y_test


if __name__ == '__main__':
    x = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    y = [11, 21, 31, 41, 51, 61, 71, 81, 91]
    theta, x_test, y_test = maximum_likelihood_estimation(x, y)
