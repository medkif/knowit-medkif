import os
import json
import pandas as pd

# Initial check if we are running the pipeline in local or in a docker 
# container.
def check_is_running_in_docker()->bool:
    """Check if code is running inside a Docker container"""
    is_running_in_docker = os.path.exists('/.dockerenv')
    if is_running_in_docker:
        print("check_is_running_in_docker: Running in docker!")
    else:
        print("check_is_running_in_docker: Running locally!")
    return is_running_in_docker

# I/O stuff
def read_data(filename:str)->any:
    try:
        with open(file=filename,mode='r') as fp:
            data = json.load(fp)
    except Exception as e:
        print(f"read_data: ERROR reading file {filename}: {e}")
        raise e
    print(f'read_data: returning data with type {type(data)} ...')
    return data

def write_local_file(filename:str,content:any)->None:
    """ writes content to local filename and parses structure of content to decide how."""
    print(f"write_local_file: data to write is of is of type {type(content)}.")
    try:
        if isinstance(content,str):
            print(f'write_local_file: writing text content to {filename} ...')
            with open(file=filename,mode='w') as file:
                file.write(content)

        elif isinstance(content,(dict, list)):
            print(f'write_local_file: writing structured content to {filename} ...')
            with open(file=filename,mode='w') as file:
                json.dump(obj=content,fp=file, indent=4)

        elif isinstance(content,pd.core.frame.DataFrame):
            print(f'write_local_file: writing pandas dataframe as csv {filename} ...')
            content.to_csv(filename,index=False)
        else:
            print('write_local_file: Nothing gets written!')
    except Exception as e:
        print(f"write_local_file: ERROR writing file to {filename}: {e}")
        raise e
