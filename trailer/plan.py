# Edit list: (kind, id, seconds, options). 24 fps. Beat = 0.6 s (100 BPM) from the logo on.
FPS=24
E=[('shot','A1',4.0,dict(fin=1.2)),('shot','A2',3.0,{}),('shot','A4',3.6,{}),('shot','A3',3.6,{}),('shot','A5',3.4,{}),
 ('card','present',2.4,{}),('shot','N1',4.8,dict(din=.8)),
 ('shot','B1',1.8,{}),('shot','B2',1.8,{}),
 ('card','logo',2.8,{}),('shot','L1',4.4,dict(din=.8,title='logo')),
 ('shot','M1',1.8,{}),('shot','M2',1.8,{}),('shot','M3',1.8,{}),('shot','M4',1.8,{}),('shot','M5',1.8,{}),('shot','M10',1.8,{}),('shot','M9',1.8,{}),('shot','M8',3.6,{}),
 ('shot','M12',1.8,{}),('shot','M6',1.8,{}),('shot','M7',1.8,{}),('shot','M11',1.8,{}),('shot','M16',1.8,{}),('shot','M15',1.8,{}),('shot','M13',1.2,{}),('shot','M14',2.4,{}),
 ('shot','Q1',5.4,dict(fin=.3)),
 *[('shot',k,.6,{}) for k in ('X1','X3','X5','X2','X7','X6','X4','X9','X8')],
 ('card','logo2',1.8,{}),('shot','E1',10.2,dict(din=1.0,title='end',fout=1.4))]
def times():
    t=0;o=[]
    for k,i,d,op in E: o.append((round(t,3),k,i,d,op)); t+=d
    return o,round(t,3)
def TALK(A):  # line, time, heard through the phone
    q=A['Q1'];return [('b1',A['A2']+.55,1),('n1',A['A4']+.5,0),('n2',A['A5']+.5,0),('x2',A['M14']+1.45,0),('j4',q+.7,0),('j5',q+2.5,0)]
SUBS={'b1':'Beta, have you eaten or not?','n1':'Maa, this city stops for nobody.','n2':'So neither do I.','x2':'Are you blind?','j4':'And you, bhaiya?','j5':'Me? Another order just came in.'}
if __name__=='__main__': o,T=times();print(T)
