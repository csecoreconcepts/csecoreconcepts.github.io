"""House colours and a light grid for charts."""
import matplotlib, matplotlib.pyplot as plt
BLUE,ORANGE,AQUA,RED,VIOLET,GREEN,YELLOW,MAGENTA='#257de0','#f47230','#00b894','#ec4647','#6a4ce2','#3aa655','#e6b422','#e377b5'
INK,MUTE,GRID='#191919','#666666','#e6e8eb'
plt.rcParams.update({'axes.grid':True,'grid.color':GRID,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':GRID,'xtick.color':MUTE,'ytick.color':MUTE,'figure.dpi':110,'axes.axisbelow':True})
