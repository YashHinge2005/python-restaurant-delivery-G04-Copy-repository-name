"""show_charts.py - opens the saved charts in windows. Run main.py first."""
import os

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
CHARTS = ["hourly_orders.png", "popular_items.png",
          "delivery_histogram.png", "restaurant_delays.png"]

for name in CHARTS:
    image = mpimg.imread(os.path.join(FOLDER, name))
    plt.figure(figsize=(9, 5))
    plt.imshow(image)
    plt.axis("off")
    plt.title(name)
    plt.tight_layout()

plt.show()