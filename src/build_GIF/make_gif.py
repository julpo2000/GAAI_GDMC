import numpy as np
import matplotlib.pyplot as plt
import imageio




for i in range(60):
    blueprint = np.load("data/blueprint_test" + str(i) + ".npy")
    plt.imshow(blueprint)
    plt.savefig("GIF_images/blueprint_step" + str(i) + ".png")



images = []
for i in range(60):
    images.append(imageio.imread("GIF_images/blueprint_step" + str(i) + ".png"))

imageio.mimsave('build_gif.gif', images)