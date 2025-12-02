'''
Akond Rahman 
Nov 15, 2020
Frequency: RQ2
'''
import numpy as np 
import os 
import pandas as pd 
import time 
import datetime
import logging

forensics_logger = logging.getLogger('MLForensics')

def giveTimeStamp():
  tsObj = time.time()
  strToret = datetime.datetime.fromtimestamp(tsObj).strftime( '%Y-%m-%d %H:%M:%S' ) 
  return strToret


def getAllSLOC(df_param, csv_encoding='latin-1' ):
    total_sloc = 0
    all_files = np.unique( df_param['FILE_FULL_PATH'].tolist() ) 
    for file_ in all_files:
        total_sloc = total_sloc + sum(1 for line in open(file_, encoding=csv_encoding))
    return total_sloc


def reportProportion(res_file, output_file):
    # L4: START LOGGING
    forensics_logger.info(f"START: Proportional density report. Input: {res_file}, Output: {output_file}")

    res_df = pd.read_csv(res_file)
    repo_names = np.unique(res_df['REPO_FULL_PATH'].tolist())

    # --- 1. fields2explore DEFINITION (Fixes "Unresolved reference 'fields2explore'") ---
    fields2explore = ['DATA_LOAD_COUNT', 'MODEL_LOAD_COUNT', 'DATA_DOWNLOAD_COUNT', 'MODEL_LABEL_COUNT',
                      'MODEL_OUTPUT_COUNT',
                      'DATA_PIPELINE_COUNT', 'ENVIRONMENT_COUNT', 'STATE_OBSERVE_COUNT', 'TOTAL_EVENT_COUNT'
                      ]
    # --- 2. df_list DEFINITION (Fixes "Unresolved reference 'df_list'") ---
    df_list = []

    total_repos = len(repo_names)
    forensics_logger.info(f"STATE: Identified {total_repos} unique repositories to process.")

    for repo in repo_names:
        forensics_logger.debug(f"LOOP: Starting processing for repository: {repo}")
        print('-' * 50)
        print(repo)
        repo_entity = res_df[res_df['REPO_FULL_PATH'] == repo]

        # --- 3. all_py_size CALCULATION (Fixes "Unresolved reference 'all_py_size'") ---
        all_py_size = getAllSLOC(repo_entity)  # Assuming getAllSLOC takes the repo_entity DataFrame
        print('TOTAL_LOC:{}'.format(all_py_size))

        if all_py_size == 0:
            print('Skipping due to zero LOC')
            continue

        for field in fields2explore:
            field_res_list = repo_entity[repo_entity['CATEGORY'] == field]

            # --- 4. field_res_count CALCULATION (Fixes "Unresolved reference 'field_res_count'") ---
            field_res_count = len(field_res_list)  # Count the events for this field in the repo

            event_density = field_res_count / all_py_size

            # L4: DEBUG LOGGING
            forensics_logger.debug(f"CALC: Repo: {repo[:15]}... Field: {field}, Density: {event_density:.6f}")

            print('TOTAL_LOC:{}, CATEGORY:{}, TOTAL_EVENT_COUNT:{}, EVENT_DENSITY:{}'.format(all_py_size, field,
                                                                                             field_res_count,
                                                                                             event_density))
            print('-' * 25)

            the_tup = (repo, all_py_size, field, field_res_count, event_density)
            df_list.append(the_tup)  # Uses df_list

    # L4: EXIT LOGGING
    forensics_logger.info(f"EXIT: Report finished. Writing final DataFrame to {output_file}")

    CSV_HEADER = ['REPO_NAME', 'TOTAL_LOC', 'CATEGORY', 'TOTAL_EVENT_COUNT', 'EVENT_DENSITY']
    full_df = pd.DataFrame(df_list)
    full_df.to_csv(output_file, header=CSV_HEADER, index=False, encoding='utf-8')

def reportEventDensity(res_file, output_file): 
    res_df = pd.read_csv(res_file) 
    repo_names   = np.unique( res_df['REPO_FULL_PATH'].tolist() )
    fields2explore = ['DATA_LOAD_COUNT', 'MODEL_LOAD_COUNT', 'DATA_DOWNLOAD_COUNT',	'MODEL_LABEL_COUNT', 'MODEL_OUTPUT_COUNT',	
                      'DATA_PIPELINE_COUNT', 'ENVIRONMENT_COUNT', 'STATE_OBSERVE_COUNT',  'TOTAL_EVENT_COUNT'
                     ]
  
    df_list = [] 
    
    for repo in repo_names:
        print('-'*50) 
        print(repo)
        repo_entity = res_df[res_df['REPO_FULL_PATH'] == repo ]                         
        all_py_files   = np.unique( repo_entity['FILE_FULL_PATH'].tolist() )  
        all_py_size    = getAllSLOC(repo_entity) 
  
  
        for field in fields2explore:
            field_res_list  = repo_entity[field].tolist() 
            field_res_count = sum( field_res_list ) 
            event_density   = round( float(field_res_count * 1000 ) / float(all_py_size)  , 5) 
            print('TOTAL_LOC:{}, CATEGORY:{}, TOTAL_EVENT_COUNT:{}, EVENT_DENSITY:{}'.format( all_py_size, field, field_res_count, event_density )  )
            print('-'*25)
            
            the_tup = ( repo, all_py_size, field, field_res_count, event_density )
            df_list.append( the_tup )
            
    CSV_HEADER = ['REPO_NAME', 'TOTAL_LOC', 'CATEGORY', 'TOTAL_EVENT_COUNT', 'EVENT_DENSITY']
    full_df = pd.DataFrame( df_list ) 
    full_df.to_csv(output_file, header= CSV_HEADER, index=False, encoding= 'utf-8') 

if __name__=='__main__': 
    print('*'*100 )
    t1 = time.time()
    print('Started at:', giveTimeStamp() )
    print('*'*100 )


    # DATASET_NAME = 'TEST'
    # RESULTS_FILE = '/Users/arahman/Documents/OneDriveWingUp/OneDrive-TennesseeTechUniversity/Research/VulnStrategyMining/ForensicsinML/Output/V5_OUTPUT_TEST.csv'

#     RESULTS_FILE = 'V5_OUTPUT_MODELZOO.csv' 
#     PROPORTION_FILE = 'PROPORTION_MODELZOO.csv'   
#     DENSITY_FILE = 'DENSITY_MODELZOO.csv' 
    
#     RESULTS_FILE = 'V5_OUTPUT_GITLAB.csv' 
#     PROPORTION_FILE = 'PROPORTION_GITLAB.csv'   
#     DENSITY_FILE = 'DENSITY_GITLAB.csv' 
     
#     RESULTS_FILE = 'V5_OUTPUT_GITHUB.csv' 
#     PROPORTION_FILE = 'PROPORTION_GITHUB.csv'   
#     DENSITY_FILE = 'DENSITY_GITHUB.csv'   
    
    reportProportion( RESULTS_FILE, PROPORTION_FILE )
    print('*'*100) 
    reportEventDensity( RESULTS_FILE, DENSITY_FILE )
    print('*'*100) 

    print('*'*100 )
    print('Ended at:', giveTimeStamp() )
    print('*'*100 )