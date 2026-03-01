import pandas as pd
from .extraction import extract_file_to_df

def process_raw_data(full_zip_path):
    """Process raw data: perform merging, filtering, and calculations"""
    # Extract product data
    prod_filters = ['Aztec_Code', 'Private_Label']
    prod_data = extract_file_to_df(full_zip_path, "_prod_", prod_filters)
    prod_data = prod_data.rename({'Aztec_Code': 'prodid'}, axis='columns')
    filtered_prod = prod_data[prod_data['prodid'] >= prod_data['prodid'].min()].copy()
    filtered_prod['prodid'] = filtered_prod['prodid'].astype(int)
    
    # Extract fact data
    fact_cols = ['prodid', 'mktcode', 'pertag', 'VALUE', 'UNITS', 'VOLUME1']
    fact_data = extract_file_to_df(full_zip_path, "_fact_", fact_cols)
    fact_data['pertag'] = pd.to_datetime(fact_data['pertag'])
    
    # Extract geography data
    geog_cols = ['TagDef', 'mkttag', 'description', 'Remove', 'orderno']
    geog_data = extract_file_to_df(full_zip_path, "_geog_", geog_cols)
    geog_data = geog_data.rename({'TagDef': 'mktcode', 'mkttag': 'venue group dim key'}, axis='columns')
    
    # Extract projection data
    proj_cols = ['Venue Dim Key', 'Venue Group Dim Key', 'Week End Date', 'Projection Factor']
    proj_data = extract_file_to_df(full_zip_path, "_proj_", proj_cols)
    proj_data = proj_data.rename({
        'Venue Dim Key': 'mktcode', 
        'Venue Group Dim Key': 'venue group dim key', 
        'Week End Date': 'pertag'
    }, axis='columns')
    proj_data['pertag'] = pd.to_datetime(proj_data['pertag'])
    
    # Merge data
    data_merged = pd.merge(fact_data, filtered_prod, how="left", on="prodid")
    
    # Handle projection factor
    proj_grp = proj_data.groupby(['mktcode', 'venue group dim key', 'pertag'])['Projection Factor'].max().reset_index()
    data_final = pd.merge(data_merged, proj_grp, how="left", on=["mktcode", "pertag"])
    
    # Apply projection factor logic
    data_final.loc[data_final['Private_Label'] == 'YES', 'Projection Factor'] = 1.0
    for col in ['VALUE', 'UNITS', 'VOLUME1']:
        data_final[col] = data_final[col] * data_final['Projection Factor']
    
    # Group and summarize
    validation_df = data_final.groupby(['mktcode', 'venue group dim key', 'pertag'])[['VALUE', 'UNITS', 'VOLUME1']].sum().reset_index()
    
    return validation_df, geog_data, filtered_prod
