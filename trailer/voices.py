import sys,numpy as np;sys.path.insert(0,'tools');sys.argv=['x']
import voice
voice.L=[['n1','rahul','माँ, ये शहर किसी के लिए नहीं रुकता।',''],['n2','rahul','तो मैं भी नहीं रुकता।','']]
o,sr=voice.job('rohan');np.savez('film/new.npz',**o);print({k:len(v)/sr for k,v in o.items()})
