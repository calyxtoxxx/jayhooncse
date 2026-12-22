import cv2, numpy as np, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=r"F:\jayhooncse"
FRONT=os.path.join(ROOT,r"character-production\flow-output\selected\sunghoon_front_approved.jpg")
CLOSE=os.path.join(ROOT,r"character-production\flow-output\selected\sunghoon_closeup_approved.jpg")
front=cv2.imread(FRONT); close=cv2.imread(CLOSE)
print(front.shape,close.shape)
g1=cv2.cvtColor(front,cv2.COLOR_BGR2GRAY); g2=cv2.cvtColor(close,cv2.COLOR_BGR2GRAY)
sift=cv2.SIFT_create(nfeatures=8000,contrastThreshold=0.02)
k1,d1=sift.detectAndCompute(g1,None); k2,d2=sift.detectAndCompute(g2,None)
bf=cv2.BFMatcher(cv2.NORM_L2)
knn=bf.knnMatch(d1,d2,k=2)
good=[m for m,n in knn if m.distance<0.72*n.distance and m.queryIdx>=0]
p1=np.float32([k1[m.queryIdx].pt for m in good]); p2=np.float32([k2[m.trainIdx].pt for m in good])
# restrict matches to upper front figure (head/upper torso)
sel=(p1[:,1]>250)&(p1[:,1]<1100)
M,inl=cv2.estimateAffinePartial2D(p1[sel],p2[sel],method=cv2.RANSAC,ransacReprojThreshold=4)
print('matches',len(good),'sel',sel.sum(),'inliers',None if inl is None else int(inl.sum()))
print(M)
sel2=(p1[:,1]>250)&(p1[:,1]<800)
M2,inl2=cv2.estimateAffinePartial2D(p1[sel2],p2[sel2],method=cv2.RANSAC,ransacReprojThreshold=3)
print('head-only matches',sel2.sum(),'inliers',None if inl2 is None else int(inl2.sum())); print(M2)
if M is not None:
 A=np.vstack([M,[0,0,1]]); print('inlier pts front range',p1[sel][inl.ravel()>0][:5])
 for k,(x,y) in enumerate([(765,300),(765,400),(765,500),(700,1000),(650,500)]):
  q=A@np.array([x,y,1.0]); print((x,y),'->',q[:2])
 json.dump({'affine_front_to_closeup':M.tolist(),'head_only':None if M2 is None else M2.tolist(),'n_inliers':int(inl.sum())},open(os.path.join(HERE,'rough_affine.json'),'w'),indent=2)
