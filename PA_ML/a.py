import numpy as np
import os
import sys
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# This is code from Dr. Chris Archibald for
# the Machine Learning Programming Assignment
# in CS 470 at BYU


def JCost(X, theta, y):
    """
    Computes the least squares objective value for parameters theta
    """
    m = float(X.shape[0])  # Shape returns an int
    A = np.dot(X, theta) - y
    return (1 / (2 * m)) * np.dot(A.T, A)


def find_optimal_theta_normal(x, y):
    """
    Determines the optimal theta parameters in closed form
    """
    xTx = np.dot(x.T, x)
    xTxi = np.linalg.inv(xTx)
    xTxixT = np.dot(xTxi, x.T)
    return np.dot(xTxixT, y)


def find_optimal_theta_bgd(x, y, alpha):
    """
    This function should use Batch Gradient Descent to find the
    optimal theta parameters, given data x and labels y
    YOU COMPLETE THIS FUNCTION
    """
    # Number of examples in the training set
    m = x.shape[0]

    # Initialize theta to 0
    theta = np.zeros((x.shape[1], 1))

    # Reshape y
    y.shape = (y.shape[0], 1)

    #
    # YOUR CODE HERE TO COMPUTE OPTIMAL THETA USING
    # BATCH GRADIENT DESCENT
    #

    # Batch Gradient Descent implementation
    # Run for a 1500 iterations to ensure convergence
    num_iterations = 1500

    for iteration in range(num_iterations):
        # Compute predictions: h_theta(x) = X * theta
        predictions = np.dot(x, theta)

        # Compute errors: (h_theta(x^(i)) - y^(i))
        errors = predictions - y

        # Compute gradient: (1/m) * X^T * errors
        gradient = (1 / m) * np.dot(x.T, errors)

        # Update theta: theta := theta - alpha * gradient
        theta = theta - alpha * gradient

        # Print theta values after first iteration for verification
        if iteration == 0:
            print(f"Theta after first iteration:")
            print(f"  θ_0 = {theta[0,0]}")
            print(f"  θ_1 = {theta[1,0]}\n")

    return theta


def linear_regression():
    """
    This is the main function for the programming assignment
    It loads the data, calls the functions to find the optimal
    theta parameters, and plots out the results.
    You only need to change this function to add in your
    predictions for the two specified ages (3.5 and 7)
    But please, read it through carefully to understand what is
    going on.
    """
    # Load the data for Task A
    x_file = "pa_ml_data" + os.path.sep + "ax.dat"
    y_file = "pa_ml_data" + os.path.sep + "ay.dat"
    x = np.loadtxt(x_file)
    y = np.loadtxt(y_file)

    # Plot original data out
    plt.scatter(x, y)
    plt.xlabel("Age in years")
    plt.ylabel("Height in meters")
    plt.show()

    # Prepare the x data vector
    # Get the number of examples
    m = x.shape[0]

    # Reshape x to be a column vector
    if x.ndim == 1:
        x.shape = (m, 1)

    # Augment data with column of ones
    x = np.hstack([np.ones((m, 1)), x])

    # Run batch gradient descent to find the optimal theta
    theta = find_optimal_theta_bgd(x, y, 0.07)

    # Print out what the optimal theta is
    # print("Optimal Theta (BGD): ", theta)
    print("Optimal Theta (BGD):")
    print(f"  θ_0 = {theta[0,0]}")
    print(f"  θ_1 = {theta[1,0]}\n")

    # Plot out the linear model that you found
    plt.scatter(x[:, 1], y)
    plt.plot(x[:, 1], np.dot(x, theta))
    plt.legend(["Training Data", "Linear Regression"])
    plt.show()
    plt.close()

    # Use normal equations to find optimal theta
    # Compare this to what your BGD found
    theta_normal = find_optimal_theta_normal(x, y)
    # print("Optimal Theta (Normal)", theta_normal)
    print("Optimal Theta (Normal):")
    print(f"  θ_0 = {theta_normal[0,0]}")
    print(f"  θ_1 = {theta_normal[1,0]}\n")

    # Use theta to predict values for age 3.5 and 7
    pred3_5 = theta[0,0] + theta[1,0] * 3.5  # TODO: MAKE PREDICTION USING THETA
    pred7 = theta[0,0] + theta[1,0] * 7  # TODO: MAKE PREDICTION USING THETA
    print("Predicted Height for age 3.5: ", pred3_5)
    print("Predicted Height for age 7.0: ", pred7)

    # Display the J surface
    t0 = np.linspace(-3, 3, 100)
    t1 = np.linspace(-1, 1, 100)

    t0.shape = (len(t0), 1)
    t1.shape = (len(t1), 1)

    T0, T1 = np.meshgrid(t0, t1)

    J_vals = np.zeros((len(t0), len(t1)))
    for i in range(len(t0)):
        for j in range(len(t1)):
            t = np.hstack([t0[i], t1[j]])
            t.shape = (2, 1)
            J_vals[i, j] = JCost(x, t, y)

    J_vals = J_vals.T

    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(T0, T1, J_vals)
    print("Plotting 3D surface")
    plt.show()
    plt.close()


if __name__ == "__main__":
    linear_regression()
