import sys,cv2,numpy as np,torch
net=None
def lama(im,m):
    """im bgr uint8, m uint8 (255 = repaint)"""
    global net
    if net is None: torch.set_num_threads(4); net=torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
    h,w=im.shape[:2]; ph,pw=(8-h%8)%8,(8-w%8)%8; a=np.pad(im,((0,ph),(0,pw),(0,0)),'symmetric')[...,::-1].astype(np.float32)/255; b=(np.pad(m,((0,ph),(0,pw)),'symmetric')>0).astype(np.float32)
    with torch.inference_mode(): o=net(torch.from_numpy(a.copy()).permute(2,0,1)[None],torch.from_numpy(b)[None,None])[0].permute(1,2,0).numpy()
    o=(np.clip(o[...,::-1],0,1)*255+.5).astype(np.uint8)[:h,:w]; g=(m>0)[...,None]; return np.where(g,o,im)
