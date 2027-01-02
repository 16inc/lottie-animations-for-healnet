"""unpack an Apple font disk image: dmg -> hfs/apfs image -> pkg (xar) -> payload (cpio) -> otf/ttf"""
import sys,struct,plistlib,zlib,bz2,lzma,gzip,re,os,xml.etree.ElementTree as ET
d=open(sys.argv[1],'rb').read(); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
t=d[-512:]; assert t[:4]==b'koly'; xo,xl=struct.unpack('>QQ',t[216:232]); pl=plistlib.loads(d[xo:xo+xl]); img=bytearray()
for b in pl['resource-fork']['blkx']:
    m=b['Data']; first=struct.unpack('>Q',m[8:16])[0]; n=struct.unpack('>I',m[200:204])[0]
    for i in range(n):
        k,_,s,c,o,l=struct.unpack('>IIQQQQ',m[204+i*40:244+i*40]); 
        if k in(0xffffffff,0x7ffffffe): continue
        x=d[o:o+l]; x={0x80000005:lambda:zlib.decompress(x),0x80000006:lambda:bz2.decompress(x),0x80000008:lambda:lzma.decompress(x),1:lambda:x}.get(k,lambda:b'\0'*(c*512))()
        p=(first+s)*512; img[len(img):]=b'\0'*max(0,p+len(x)-len(img)); img[p:p+len(x)]=x
i=img.find(b'xar!'); print('image',len(img),'pkg at',i)
def xar(b):
    hs,_,cl,ul=struct.unpack('>HHQQ',b[4:24]); toc=ET.fromstring(zlib.decompress(b[hs:hs+cl])); base=hs+cl; r={}
    def walk(e,pre):
        for f in e.findall('file'):
            nm=pre+f.find('name').text; da=f.find('data')
            if da is not None: o,l=int(da.find('offset').text),int(da.find('length').text); enc=da.find('encoding').get('style'); x=bytes(b[base+o:base+o+l]); r[nm]=zlib.decompress(x) if 'gzip' in enc else bz2.decompress(x) if 'bzip2' in enc else x
            walk(f,nm+'/')
    walk(toc.find('toc'),''); return r
R=xar(bytes(img[i:])); print({k:len(v) for k,v in R.items()})
for k,v in R.items():
    if not k.endswith('Payload'): continue
    if v[:2]==b'\x1f\x8b': v=gzip.decompress(v)
    elif v[:4]==b'pbzx':
        o=12; q=b''
        while o<len(v): f,l=struct.unpack('>QQ',v[o:o+16]); c=v[o+16:o+16+l]; q+=lzma.decompress(c) if c[:6]==b'\xfd7zXZ\0' else c; o+=16+l
        v=q
    o=0
    while v[o:o+6]==b'070707':
        ns=int(v[o+59:o+65],8); fs=int(v[o+65:o+76],8); nm=v[o+76:o+76+ns-1].decode(); x=v[o+76+ns:o+76+ns+fs]; o+=76+ns+fs
        if nm.lower().endswith(('.ttf','.otf')): open(f'{out}/{os.path.basename(nm)}','wb').write(x); print(os.path.basename(nm),len(x))
        if nm=='TRAILER!!!': break
