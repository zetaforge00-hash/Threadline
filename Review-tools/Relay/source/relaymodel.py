from xgboost import XGBClassifier
import numpy as np
def infer(v,ij,folder):
    output=[]
    for model in ['ridge','visible','incident']:
        tree=XGBClassifier(n_jobs=2)
        tree.load_model(folder/(model+'.ubj'))
        output.append(tree.predict(v,output_margin=True)[ij])
    return np.stack(output,axis=1)
