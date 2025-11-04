import pandas as pd
import numpy as np
import logging
class EMPPreprocessing():
    def __init__(self,**kwargs) -> None:
        self.logger = logging.getLogger("pcpl")
        self.setting = {}
        self.setting.update(kwargs)
     
        self.logger.info('data preprocessing starts')
        
        if self.setting["pre_proc"]['new_master_data']=="no":
            self.reload_dev_data()
        else:
            self.read_master_data()
            if self.setting["pre_proc"]['clean_master']=="yes":
                self.clean_master_data()
            if self.setting["pre_proc"]["merge_niche_categories"]=="yes":
                self.build_cat_dict()
                self.get_merged_cat()
            self.build_development_data()
   
    def read_master_data(self):
        try:
            self.df_master = pd.read_excel(self.setting['master_data'],
                self.setting['master_sheet'])
            row,col = self.df_master.shape
            self.logger.info(f"{row} records read from master data with {col} variables")
        except Exception as err:
            self.logger.error(f"problem in reading master data: {err}")
    def clean_master_data(self):
        self.df_master = self.df_master.drop_duplicates([
             self.setting['item_desc'],
             self.setting['category_desc']],
             keep='first'
            )
        self.df_master = self.df_master[~self.df_master[self.setting['category_desc']].isnull()]
        self.df_master = self.df_master[~self.df_master[self.setting['item_desc']].isnull()]
        self.logger.info(f"{self.df_master.shape[0]} records saved in the master after cleaning")

    def build_cat_dict(self):
        self.d_cat = self.df_master[self.setting['category_desc']].value_counts(normalize=True).to_dict()
    def merge_cat(self,cat):
        if self.d_cat[cat] < self.setting['category_threshhold_to_merge']:
            return 'Other Categories'
        else:
            return cat
    def get_merged_cat(self):
        self.df_master['merged_cat'] = self.df_master[self.setting['category_desc']].apply(self.merge_cat)
        self.logger.info(f"final categories are {self.df_master['merged_cat'].unique()}")
    def cat_prob(self,cat):
        return self.d_cat[cat]
    def get_merged_cat_prob(self):
        """ update category dict for category prob for sampling using PPS """
        self.d_cat = self.df_master['merged_cat'].value_counts(normalize=True).to_dict()
        self.logger.info(f"category probabilities are {self.d_cat}")
        self.df_master['merged_cat_prob'] = self.df_master['merged_cat'].apply(self.cat_prob)       
        
    def build_development_data(self):
        if self.setting["sample_for_dev_data"]=="yes":
            self.get_merged_cat_prob()
            n_sample = int(self.df_master.shape[0]*self.setting['sample_size'])
            self.df_dev = self.df_master.sample(n_sample, replace=False, weights='merged_cat_prob', axis=0)
        else:
            self.df_dev = self.df_master
        self.df_dev.to_csv("dev_data.csv",index=False)
        self.logger.info(f'data has been prepared for the models and saved in dev_data.csv')
    def reload_dev_data(self):
        self.df_dev = pd.read_csv("dev_data.csv")
    
        