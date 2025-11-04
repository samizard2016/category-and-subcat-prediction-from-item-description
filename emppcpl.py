from emp_preprocessing import EMPPreprocessing
from models import EMPModels
import json
import logging

class EMPPCCPL():
    """
    EMP product category classifications pipeline - this includes both data preprocessing 
    and modeling
    """
    def __init__(self):
      self.set_logger()
      with open("emp_cat_models.json") as f:
        self.settings = json.load(f)
    def prepare_the_dataset(self):
      data_pp = EMPPreprocessing(**self.settings)      
    def config_models(self):
      d = {}
      d['data'] = 'dev_data.csv'
      d['item_desc'] = self.settings['item_desc']
      d['category_desc'] = self.settings['category_desc']
      d['test_size'] = self.settings['test_size']
      d['cv'] = self.settings['cv']
      d["new data to classify"] = self.settings["new data to classify"]
      d["new data ws"] = self.settings["new data ws"]
      d["training and predictions"] = self.settings['training and predictions']
      d["new data item"] = self.settings["new data item"]
      self.models = EMPModels(**d)
    def get_cv_scores(self):
      return self.models.get_cv_scores()

    def set_logger(self):
      logging.basicConfig(
          format="%(asctime)s %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s",
          datefmt="%d-%m-%Y %H:%M:%S",
          level=logging.INFO,
          filename="pcpl.log",
      )
      self.logger = logging.getLogger('pcpl')
      self.logger.info("A new session of emppccpl starts")
if __name__=="__main__":
  pc = EMPPCCPL()
  pc.prepare_the_dataset()
  pc.config_models()
  print(f"CV scores: {pc.get_cv_scores()}")
  pc.models.predict_by_model()
  print('done')