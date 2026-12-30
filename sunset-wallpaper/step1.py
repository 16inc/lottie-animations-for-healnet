import cv2,numpy as np; from lama import lama
im=cv2.imread('src.png'); m=cv2.imread('m_her.png',0)
s=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); ms=(cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)>0).astype(np.uint8)*255
a=lama(s,ms); cv2.imwrite('p_half.png',a); b=lama(im,m); cv2.imwrite('p_full.png',b)
cv2.imwrite('t_p.jpg',np.concatenate([cv2.resize(a,(1672,940)),b[:940]],0))
