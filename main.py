import os,sys
from math import gcd
# deterministic Miller-Rabin bases for n < 2^64
BASES=(2,325,9375,28178,450775,9780504,1795265022)
SMALL=(2,3,5,7,11,13,17,19,23,29,31,37)
def is_prime(n):
    for p in SMALL:
        if n%p==0:
            return n==p
    d=n-1;s=0
    while d&1==0:
        d>>=1;s+=1
    for a in BASES:
        if a%n==0:
            continue
        x=pow(a,d,n)
        if x==1 or x==n-1:
            continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1:
                break
        else:
            return False
    return True
def rho(n):
    if n%2==0:
        return 2
    # Brent's Pollard rho, deterministic seeds
    for seed in range(1,1000):
        y=2;c=(3 if seed==1 else seed*2654435761%n or 1);m=256
        g=r=q=1
        while g==1:
            x=y
            for _ in range(r):
                y=(y*y+c)%n
            k=0
            while k<r and g==1:
                ys=y
                for _ in range(min(m,r-k)):
                    y=(y*y+c)%n
                    q=q*abs(x-y)%n
                g=gcd(q,n);k+=m
            r<<=1
        if g==n:
            g=1
            while g==1:
                ys=(ys*ys+c)%n
                g=gcd(abs(x-ys),n)
        if g!=n:
            return g
    return n
def factor(n,out):
    if n==1:
        return
    if is_prime(n):
        out.append(n);return
    d=rho(n)
    factor(d,out);factor(n//d,out)
def solve(data):
    nums=list(map(int,data.split()))
    if not nums:
        return ''
    vals=nums[1:1+nums[0]]
    results=[None]*len(vals)
    hard=[]
    for i,v in enumerate(vals):
        # 0 and 1 have no prime factors; keep them out of the rho path
        if v<2:
            results[i]=[]
        elif is_prime(v):
            results[i]=[v]
        else:
            hard.append(i)
    def work(idxs):
        out={}
        for i in idxs:
            f=[];factor(vals[i],f);f.sort();out[i]=f
        return out
    done=None
    if len(hard)>=8:
        try:
            import json
            workers=min(4,os.cpu_count() or 1,len(hard))
            if workers>1:
                chunks=[hard[i::workers] for i in range(workers)]
                readers=[];pids=[]
                for ch in chunks:
                    r,w=os.pipe();pid=os.fork()
                    if pid==0:
                        os.close(r)
                        os.write(w,json.dumps(work(ch)).encode());os.close(w);os._exit(0)
                    os.close(w);readers.append(r);pids.append(pid)
                done={}
                for r in readers:
                    data=b''
                    while True:
                        b=os.read(r,65536)
                        if not b:break
                        data+=b
                    os.close(r);done.update({int(k):v for k,v in json.loads(data).items()})
                for pid in pids:os.waitpid(pid,0)
        except Exception:
            done=None
    if done is None:
        done=work(hard)
    for i,f in done.items():
        results[i]=f
    lines=[' '.join(map(str,f)) for f in results]
    return '\n'.join(lines)+('\n' if lines else '')
def main():
    try:
        files=os.listdir('/input')
    except OSError:
        files=[]
    if files:
        f=files[0]
        with open('/input/'+f) as fh:
            data=fh.read()
        os.makedirs('/output',exist_ok=True)
        with open('/output/'+f[:-2]+'out','w') as fh:
            fh.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.read()))
if __name__=='__main__':
    main()
