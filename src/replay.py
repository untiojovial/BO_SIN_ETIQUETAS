"""Re-batch the eight fixed Phase IV averages. These are not new robot trials."""
import csv,hashlib
from itertools import permutations
from pathlib import Path
import numpy as np
from design import incidence,rank,separating
from gaussian import COMMIT

PATH='research/phase4/transfer/pilot10/summary.csv'
BLOB='048437bd401e14e049654119730d5c9f6065e2a1'


def aggregate(csv_path):
    b=Path(csv_path).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==BLOB
    rows=list(csv.DictReader(b.decode().splitlines()))
    objects=sorted({r['object_id'] for r in rows})
    methods=sorted({r['method'] for r in rows})
    values={(r['object_id'],r['method']):float(r['auc_mean']) for r in rows}
    assert (len(objects),len(methods),len(rows),len(values))==(6,8,48,48)
    assert all(int(r['n_seeds'])==2 for r in rows)
    return {m:sum(values[o,m] for o in objects)/6 for m in methods}


def menu(bits):
    return [tuple(i for i in range(8) if (i>>b)&1==v) for b in bits for v in (0,1)]


def run(scores):
    names=sorted(scores)
    v=np.array([scores[m] for m in names])
    assert len(v)==8 and (v==v.max()).sum()==1
    pos=np.array(list(permutations(range(8))))
    values=v[pos]
    output=dict(source='https://github.com/untiojovial/AXISFORGE3D/blob/'+COMMIT+'/'+PATH,
                blob=BLOB,means=scores,placements=len(pos),designs={})
    for key,bits in [('repeat',(0,0,0)),('bits',(0,1,2))]:
        E=menu(bits)
        A=incidence(8,E)
        assert np.all(A.sum(0)==3) and np.all(A.sum(1)==4)
        readings=np.max(values[:,np.array(E)],axis=2)
        # Keep all positions whose column matches membership of the global maximum.
        def decode(rows):
            y=readings[:,rows]
            pattern=y==y.max(axis=1,keepdims=True)
            ok=(pattern[:,:,None]==A[rows][None,:,:]).all(axis=1)
            count=ok.sum(1)
            assert np.all(count>0)
            hits=((values==v.max())&ok).sum(1)/count
            loss=v.max()-(values*ok).sum(1)/count
            return float(hits.mean()),float(loss.mean())
        hit,reg=decode(list(range(6)))
        failure=[decode([j for j in range(6) if j!=i])[0] for i in range(6)]
        output['designs'][key]=dict(edges=E,rank=rank(A),separating=separating(A),
                                  hit=hit,expected_gap=reg,worst_one_lost=min(failure))
    assert output['designs']['bits']['hit']==1
    assert output['designs']['repeat']['hit']==.25
    return output


if __name__=='__main__':
    import sys,json
    print(json.dumps(run(aggregate(sys.argv[1])),indent=2))
