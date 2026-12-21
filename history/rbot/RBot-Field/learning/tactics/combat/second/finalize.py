from evolve import *
if __name__=='__main__':
 d=read('defend.json')
 net=read('../evalA.weights.json')[:4]+[d['nets'][d['scores'].index(max(d['scores']))][4]]
 evaluate("evalB",net,800000)
 evaluate("recheck",net,801000,2,['ancestor','previous'])
