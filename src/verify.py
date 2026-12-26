"""Replay into memory and compare every stored data field. No network or writes."""
import sys,json
from pathlib import Path
import numpy as np
from blocks import run as blocks
from budget import run as budget
from metadata import run as metadata
from bit_bo import run as bits
from design import run as theory
from two_rounds import run as two
from gaussian import reference,verify_components
from pilot import run as pilot
from replay import run as replay,aggregate,PATH

ROOT=Path(__file__).resolve().parents[1]


def check(a,b,path):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for key in a:
            check(a[key],b[key],path+'/'+key)
    elif isinstance(a,(list,tuple)):
        if np.asarray(a).dtype.kind in 'iuf':
            np.testing.assert_allclose(a,b,rtol=3e-9,atol=0,err_msg=path)
        else:
            assert len(a)==len(b),path
            for i,(x,y) in enumerate(zip(a,b)):
                check(x,y,path+'/'+str(i))
    else:
        assert (np.isclose(a,b,rtol=3e-9,atol=0) if isinstance(a,float) else a==b),path


def saved(key):
    return json.loads((ROOT/'results'/(key+'.json')).read_text(encoding='utf-8'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use python without -O')
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else None
    src=reference(folder/'axisforge_bo') if folder else None
    scores=aggregate(folder/PATH) if folder else saved('replay')['means']
    print('mode:', 'AxisForge + CSV' if folder else 'local kernel + stored aggregates')
    print('max component error',verify_components(src))
    for k,data in [('design',theory()),('two',two()),('metadata',metadata()),('bit_bo',bits()),('replay',replay(scores)),('pilot',pilot(src)),('budget',budget()),('blocks',blocks())]:
        check(data,saved(k),k)
        print(k,'OK')
