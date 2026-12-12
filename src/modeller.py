"""Sabit model ayarları (yol haritası 3.3, K2). Test verisine bakılarak ayar yapılmaz; eşik 0,5."""
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

MODELLER = ("lr", "rf", "xgb")


def model_kur(ad: str, tohum: int):
    if ad == "lr":
        return LogisticRegression(max_iter=1000, C=1.0)  # lbfgs: deterministik, tohum etkisiz
    if ad == "rf":
        return RandomForestClassifier(n_estimators=300, random_state=tohum, n_jobs=-1)
    if ad == "xgb":
        # subsample < 1 iken hist algoritmasının satır örneklemesi iş parçacığı sayısına bağlıdır: aynı tohum,
        # 12 ve 32 iş parçacığında farklı sonuç verir. Bilgisayardan bağımsız olması için n_jobs=1.
        return XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.1, subsample=0.8,
                             colsample_bytree=0.8, tree_method="hist", device="cpu",
                             random_state=tohum, n_jobs=1)
    raise ValueError(ad)
