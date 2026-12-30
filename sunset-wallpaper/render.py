# render every frame with 4 workers, in order, into one continuous stream
import sys,os,subprocess; OWs,FA_,FB_,OUT_=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; ENC_=sys.argv[5:]; sys.argv=['anim.py',OWs,'x']
exec(open('anim.py').read().split("if __name__=='__main__'")[0]); W_=4; PIPES_=[]
for w in range(W_):
    rd_,wr_=os.pipe(); pid=os.fork()
    if pid==0:
        os.close(rd_)
        with os.fdopen(wr_,'wb') as f:
            for i in range(FA_+w,FB_,W_): f.write(frame(i).tobytes())
        os._exit(0)
    os.close(wr_); PIPES_.append(os.fdopen(rd_,'rb'))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',*ENC_,OUT_],stdin=subprocess.PIPE); NB_=OW*OH*3
for i in range(FA_,FB_): 
    p.stdin.write(PIPES_[(i-FA_)%W_].read(NB_))
    if i%60==0: print(i,flush=True)
p.stdin.close(); print('ffmpeg',p.wait())
