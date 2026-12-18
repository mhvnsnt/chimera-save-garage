import struct,json,sys
import meshoptimizer as m
src,dst=sys.argv[1],sys.argv[2]
d=open(src,'rb').read()
ln=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+ln])
off=20+ln; bln=struct.unpack('<I',d[off:off+4])[0]; binbuf=d[off+8:off+8+bln]
# fallback buffer is last?
buffers=j['buffers']
# meshopt bufferViews reference buffer with fallback
newbin=bytearray(); newbvs=[]
for bv in j['bufferViews']:
    ext=bv.get('extensions',{}).get('EXT_meshopt_compression')
    if ext:
        comp=binbuf[ext['byteOffset']:ext['byteOffset']+ext['byteLength']]
        count,stride=ext['count'],ext['byteStride']
        mode=ext['mode']
        if mode=='ATTRIBUTES':
            out=m.decode_vertex_buffer(count,stride,comp)
        elif mode=='TRIANGLES':
            out=m.decode_index_buffer(count,stride,comp)
        elif mode=='INDICES':
            out=m.decode_index_sequence(count,stride,comp)
        else: raise Exception(mode)
        filt=ext.get('filter','NONE')
        if filt=='OCTAHEDRAL': out=m.decode_filter_oct(out,count,stride)
        elif filt=='QUATERNION': out=m.decode_filter_quat(out,count,stride)
        elif filt=='EXPONENTIAL': out=m.decode_filter_exp(out,count,stride)
        data=bytes(out)
    else:
        data=binbuf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
    while len(newbin)%4: newbin.append(0)
    nb=dict(bv); nb.pop('extensions',None); nb['buffer']=0; nb['byteOffset']=len(newbin); nb['byteLength']=len(data)
    newbvs.append(nb); newbin+=data
j['bufferViews']=newbvs; j['buffers']=[{'byteLength':len(newbin)}]
j['extensionsUsed']=[e for e in j.get('extensionsUsed',[]) if e!='EXT_meshopt_compression']
j.pop('extensionsRequired',None)
js=json.dumps(j).encode(); js+=b' '*((4-len(js)%4)%4)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(newbin))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(newbin),b'BIN\x00')+bytes(newbin)
open(dst,'wb').write(out); print('OK',len(out))
