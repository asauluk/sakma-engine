import sys;sys.argv=['x','/tmp/jb']
exec(open('edge.py').read().split("al={")[0])
for n,c in (('queens off',C['queens off']),('neither castled',C['neither castled'])):
    (a,d),(ba,bd),N=stats(U,c);print(n,N,'edge %.2f'%a,np.quantile(ba,[.0125,.9875]).round(2),'v elsewhere %.2f'%d,np.quantile(bd,[.0125,.9875]).round(2))
