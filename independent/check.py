from pathlib import Path
import subprocess as sp, sys,json,hashlib
here=Path(__file__).resolve().parent
def logged(command,f):
    data=sp.check_output(command,cwd=here,text=True)
    assert data==(here/f).read_text(encoding='ascii'),f
    print('verified',f,flush=True)
    return data

def compare():
    assert __debug__
    a=logged([sys.executable,'-I','-B','symbolic.py'],'symbolic.txt')
    b=logged(['node','max.mjs'],'max.txt')
    for x,y in zip(map(json.loads,a.splitlines()),map(json.loads,b.splitlines()),strict=True):
        assert set(x)&set(y)=={'w','k','nodes','ends','freeDNA','allDNA','charges','endsByOnes'}
        for key in set(x)&set(y):
            assert str(x[key])==str(y[key]),(key,x,y)
    assert hashlib.sha256((here/'choice-15-16.dat').read_bytes()).hexdigest()=='5d5f277109096ba7062fd12c85cff96461baa97f0e2745bf938af200b5d9be98'
    print('all five independent counts agree, including each weight',flush=True)
    logged([sys.executable,'-I','-B','cyclic.py','--direct'],'cyclic.txt')

if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    compare()
