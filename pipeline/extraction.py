import gc
from io import BytesIO
import pyarrow.csv as pv
import py7zr

'''
def extract_config_to_df(zip_location):
    """Extract .config file from 7z archive"""
    with py7zr.SevenZipFile(zip_location, mode="r") as archive:
        all_files = archive.getnames()
        file_config = [file for file in all_files if file.endswith(".config")][0]
        extracted_data = archive.read([file_config])
        config_pv = pv.read_csv(
            BytesIO(extracted_data[file_config].read()),
            parse_options=pv.ParseOptions(delimiter="=")
        )
    config_df = config_pv.to_pandas()
    config_df = config_df.set_index("Temple_DB_Name")
    gc.collect()
    return config_df
'''

def extract_file_to_df(zip_location, file_text, usecols=None):
    """Extract specified .dat and .meta files from 7z archive and convert to DataFrame"""
    with py7zr.SevenZipFile(zip_location, mode="r") as archive:
        all_files = archive.getnames()
        file_header = [file for file in all_files if file_text in file and file.endswith(".meta")][0]
        file_data = [file for file in all_files if file_text in file and file.endswith(".dat")][0]
        extracted_data = archive.read([file_data, file_header])
        
        header_pv = pv.read_csv(
            BytesIO(extracted_data[file_header].read()),
            read_options=pv.ReadOptions(autogenerate_column_names=True),
            parse_options=pv.ParseOptions(delimiter="|")
        )
        columns = header_pv.to_pandas().iloc[0].tolist()
        
        if usecols is not None:
            missing = set(usecols) - set(columns)
            if missing:
                raise ValueError(f"Requested columns not found in header: {missing}")
                
        body_pv = pv.read_csv(
            BytesIO(extracted_data[file_data].read()),
            read_options=pv.ReadOptions(column_names=columns),
            parse_options=pv.ParseOptions(delimiter="|"),
            convert_options=pv.ConvertOptions(include_columns=usecols)
        )
            
    body_df = body_pv.to_pandas()
    gc.collect()
    return body_df
