#facem grafice in matplotlib ca sa analizam scorul
import numpy as np
import matplotlib.pyplot as plt
from storage import Score, load_score

"""
docs matplotlib
https://matplotlib.org/stable/gallery/lines_bars_and_markers/bar_colors.html

"""

conditii = ["senin", "ploaie", "ninsoare", "furtuna", "ceata"]

def to_mpl(rgb):#mpl vrea doar valori intre 0 si 1 pt rgba
    return tuple(c / 255 for c in rgb)

bar_colors = {
    "senin": to_mpl((135, 206, 235)),
    "ploaie": to_mpl((165, 165, 165)),
    "ninsoare": to_mpl((243, 246, 251)),
    "furtuna": to_mpl((116, 120, 128)),
    "ceata": to_mpl((201, 200, 199))
}

def average_by_weather(scores):
    averages = {}

    for cond in conditii:
        lista_cond = list(filter(lambda x: x.condition == cond, scores))
        if lista_cond:
            puncte = list(map(lambda x: x.points, lista_cond))
            averages[cond] = float(np.mean(puncte))
    return averages

def show_average_chart():#average scor pe weather type
    scores = load_score()
    averages = average_by_weather(scores)

    if not averages:
        print("Nu exista scoruri salvate inca")
        return
    
    fig, ax = plt.subplots()

    nume = list(averages.keys())#doar tipurile de vreme unde avem valori salvate
    counts = list(averages.values())

    ax.bar(nume, counts, color=[bar_colors[x] for x in nume])

    ax.set_ylabel('Media')
    ax.set_title('Scor mediu in functie de vreme')

    plt.show()

if __name__ == "__main__":
    show_average_chart()