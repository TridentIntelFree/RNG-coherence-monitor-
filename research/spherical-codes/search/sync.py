L=open('eff.txt').read().splitlines();L[1]=open('tgt.txt').read().strip();open('eff.txt','w').write('\n'.join(L)+'\n')
