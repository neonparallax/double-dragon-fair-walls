import struct
def make(orig,mod):
    assert len(orig)==len(mod)
    out=bytearray(b'PATCH'); i=0; n=len(orig)
    while i<n:
        if orig[i]==mod[i]: i+=1; continue
        s=i
        while i<n and i-s<0xFFFF and (orig[i]!=mod[i] or (i+1<n and orig[i+1]!=mod[i+1] and i+1-s<0xFFFF)):
            i+=1
        if s==0x454f46: s-=1
        out+=s.to_bytes(3,'big')+(i-s).to_bytes(2,'big')+mod[s:i]
    out+=b'EOF'; return bytes(out)
def apply(orig,patch):
    d=bytearray(orig); assert patch[:5]==b'PATCH'; p=5
    while patch[p:p+3]!=b'EOF':
        o=int.from_bytes(patch[p:p+3],'big'); s=int.from_bytes(patch[p+3:p+5],'big'); p+=5
        if s==0:
            r=int.from_bytes(patch[p:p+2],'big'); v=patch[p+2]; p+=3
            if o+r>len(d): d.extend(b'\0'*(o+r-len(d)))
            d[o:o+r]=bytes([v])*r
        else:
            if o+s>len(d): d.extend(b'\0'*(o+s-len(d)))
            d[o:o+s]=patch[p:p+s]; p+=s
    return bytes(d)
EOF_=None
