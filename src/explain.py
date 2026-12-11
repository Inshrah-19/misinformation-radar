"""Which words pushed a linear model (Logistic Regression / SVM) towards Fake or Real for one text."""
import numpy as np


def top_terms(obj, text, k=8):
    """obj: dict(vectorizer, model, svd=None) saved by notebook 05. Returns (top_fake, top_real) lists of words."""
    if obj.get("svd") is not None or not hasattr(obj["model"], "coef_"):
        return [], []
    X = obj["vectorizer"].transform([text]).tocoo()
    if X.nnz == 0:
        return [], []
    names = obj["vectorizer"].get_feature_names_out()
    contrib = X.data * obj["model"].coef_[0][X.col]
    order = np.argsort(contrib)
    fake = [names[X.col[i]] for i in order[::-1][:k] if contrib[i] > 0]
    real = [names[X.col[i]] for i in order[:k] if contrib[i] < 0]
    return fake, real
