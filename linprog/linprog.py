import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.axes3d import Axes3D



W = np.arange(1, 5, 0.01)
H = np.arange(1, 5, 0.01)

cost = 20*W**2 + 180* 1/W
min_cost = np.min(cost)
min_w = W[np.argmin(cost)]
plt.plot(W, cost)
plt.scatter(min_w, min_cost)
plt.savefig("cost.png")

fig = plt.figure()
ax: Axes3D = fig.add_subplot(111, projection='3d')
W, H = np.meshgrid(W, H)
V = 2*W*W*H
surf = ax.plot_surface(W, H, V)
plt.savefig("mypjlot.png")

