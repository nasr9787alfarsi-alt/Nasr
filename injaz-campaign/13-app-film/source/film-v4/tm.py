"""One clock for picture, sound and titles. W: film frame -> story frame; U: story frame -> film frame."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
NF=1032
K=np.array([(-40,-40),(0,0),(150,150),(186,180),(225,210),(251,230),(290,248),(310,266),(364,304),(386,326),(450,382),(472,403),(522,446),(549,472),(594,508),(624,536),(660,561),(705,602),(753,650),(1100,997)],float)
_x=np.arange(-40,1100.01,.25); _y=gaussian_filter1d(np.interp(_x,K[:,0],K[:,1]),12,mode="nearest"); _y[_x<=139]=_x[_x<=139]
W=lambda n:float(np.interp(n,_x,_y)); U=lambda f:float(np.interp(f,_y,_x))
if __name__=="__main__": print({f:round(U(f),1) for f in(150,172,210,230,266,304,326,382,412,437,446,474,508,536,561,572,602,642,648,694,744,786,812,828,905)})
