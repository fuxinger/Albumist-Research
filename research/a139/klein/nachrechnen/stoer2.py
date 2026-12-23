s=open('/tmp/nr/mein/stoer.py').read().replace("st=(Q=='stoerer')&(W[:,j]==1);","st=((Q=='stoerer') if name=='sammlung' else np.isin(Q,['stoerer','reise']))&(W[:,j]==1);").replace("'4000'","'2000'")
exec(s)
