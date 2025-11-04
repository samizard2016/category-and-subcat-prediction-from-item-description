import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import SGDClassifier
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.metrics import f1_score
import logging
import joblib

class EMPModels():
    def __init__(self,**kwargs) -> None:
        self.settings = {}
        self.settings.update(kwargs)
        self.logger = logging.getLogger('pcpl')
        self.upload_data()
        self.prepare_train_test_data_category()
        # define the model pipeline
        self.models()
    def upload_data(self):
        try:
            self.df_category = pd.read_csv(self.settings['data'])
            self.logger.info(f"uploaded dev data {self.settings['data']}")
        except Exception as err:
            self.logger.error(f"failed to load model dev data: {err}")
    def prepare_train_test_data_category(self):
        try:
            X = self.df_category[self.settings['item_desc']]
            y = self.df_category[self.settings['category_desc']]
            test_size = self.settings['test_size']
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=test_size,random_state=42)
            self.logger.info(f"train-test split successfully done with {test_size*100.0}% test size")
        except Exception as err:
            self.logger.error(f"train-test split failed: {err}")

    def models(self):
        sgd = Pipeline([
        ("count vectorizer", CountVectorizer(stop_words="english", max_features=3000)),
        ("sgd", SGDClassifier(loss="modified_huber"))])
        sgd_tfidf = Pipeline([
        ("tfidf_vectorizer", TfidfVectorizer(stop_words="english", max_features=3000)),
        ("sgd", SGDClassifier(loss="modified_huber"))])

        svc = Pipeline([
        ("count_vectorizer", CountVectorizer(stop_words="english", max_features=3000)),
        ("linear svc", SVC(kernel="linear"))])
        svc_tfidf = Pipeline([
        ("tfidf_vectorizer", TfidfVectorizer(stop_words="english", max_features=3000)),
        ("linear svc", SVC(kernel="linear"))])
        nb = Pipeline([
        ("count_vectorizer", CountVectorizer(stop_words="english", max_features=3000)),
        ("MNB", MultinomialNB()) ])
        nb_tfidf = Pipeline([
        ("tfidf_vectorizer", TfidfVectorizer(stop_words="english", max_features=3000)),
        ("MNB", MultinomialNB())])
   
        self.emp_models = [
            ("sgd", sgd),
            ("sgd_tfidf", sgd_tfidf),
            ("svc", svc),
            ("svc_tfidf", svc_tfidf),
            ("mnb",nb),
            ("mnb_tfidf",nb_tfidf),
            ]
        self.logger.info("model pipeline has been defined")
    def get_cv_scores(self):
        scores = [(name, cross_val_score(model, 
                    self.X_train, 
                    self.y_train, 
                    cv=self.settings['cv']).mean()) 
                    for name, model in self.emp_models]
        scores = sorted(scores, key=lambda x: -x[1])
        return scores
    @property
    def tfidf_parameters():
        parameters = {'tfidf__ngram_range': [(1, 1), (1, 2)],
                'tfidf__use_idf': (True, False),
                'tfidf__max_df': [0.25, 0.5, 0.75, 1.0],
                'tfidf__max_features': [10, 50, 100, 250, 500, 1000, None],
                'tfidf__stop_words': ('english', None),
                'tfidf__smooth_idf': (True, False),
                'tfidf__norm': ('l1', 'l2', None),
                }
        return parameters
    def get_best_tfidf_estimator(self,pipeline: Pipeline):
        grid = GridSearchCV(pipeline, self.tfidf_parameters, cv=self.d_models['cv'], verbose=1)
        grid.fit(self.X_train, self.y_train)
        return grid.best_estimator_
    def predict_category(self):
        """"
        predictions by all six models
        """
        wb, ws = self.settings["new data to classify"],self.settings["new data ws"]
        try:
            self.new_data = pd.read_excel(wb,sheet_name=ws)
        except Exception as err:
            self.logger.error(f"could not open data {wb} to predict on: {err}")
        preds = []
        for model in self.emp_models:
            try:
                if self.settings['training and predictions']=="yes":
                    model[1].fit(self.X_train,self.y_train)
                    pred = model[1].predict(self.new_data[self.settings['new data item']])
                else:
                    pred = model[1].predict(self.new_data[self.settings['new data item']])
                self.logger.info(f"predictions performed successfully by {model[0]}")
            except Exception as err:
                self.logger.error(f"probelm in predicting: {err}")
            preds.append(pred)
        return preds
    def predict_by_model(self):
        preds = self.predict_category()
        for indx,pred in enumerate(preds):
            self.new_data[self.emp_models[indx][0]] = pred
        self.get_most_frequent_pred()
    def get_the_most_frequent(self,row):
        pred_cats = []
        for model in self.emp_models:
            pred_cats.append(row[model[0]])
        tdf = pd.DataFrame({'cat':pred_cats})
        fcat = tdf.cat.value_counts().index[0]
        return fcat
    def get_score(self,row):
        pred_cats = []
        for model in self.emp_models:
            pred_cats.append(row[model[0]])
        tdf = pd.DataFrame({'cat':pred_cats})
        score = tdf.cat.value_counts()[0]
        return score
    def get_most_frequent_pred(self):
        wb = self.settings["new data to classify"]
        self.new_data['most_freq_cat_predicated'] \
            = self.new_data.apply(self.get_the_most_frequent,axis=1)
        self.new_data['score'] = self.new_data.apply(self.get_score,axis=1)
        self.new_data.to_excel(f"{wb.split('.')[0]}_classified.xlsx")