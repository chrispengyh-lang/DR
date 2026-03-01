import pandas as pd
from datetime import timedelta

def aggregate_rolling_periods(df, geog_data):
    """Execute rolling 52-week period aggregation"""
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
    
    df['pertag'] = pd.to_datetime(df['pertag'])
    target_date = df['pertag'].max()
    min_date = df['pertag'].min()
    
    #print(f"Week ending date: {target_date.strftime('%Y-%m-%d')}")
    
    results = []
    current_end = target_date
    
    while current_end >= min_date:
        current_start = current_end - timedelta(weeks=52) + timedelta(days=1)
        period_label = f"52 w/e {current_end.strftime('%d-%m-%y')}"
        
        mask = (df['pertag'] >= current_start) & (df['pertag'] <= current_end)
        period_df = df[mask]
        
        if not period_df.empty:
            summary = period_df.groupby('venue group dim key').agg({
                'VALUE': 'sum',
                'UNITS': 'sum',
                'VOLUME1': 'sum',
                'pertag': 'count'
            }).reset_index()
            
            summary.columns = ['venue group dim key', 'VALUE_sum', 'UNITS_sum', 'VOLUME1_sum', 'weeks_count']
            summary['period'] = period_label
            summary['period_end'] = current_end
            results.append(summary)
        
        current_end = current_end - timedelta(weeks=52)
        
    if not results:
        return None

    # Concatenate results and map geography descriptions
    final_df = pd.concat(results, ignore_index=True)
    geog_data['venue group dim key'] = geog_data['venue group dim key'].astype(str).str.strip()
    geog_data['description'] = geog_data['description'].astype(str).str.strip()
    
    map_desc = dict(zip(geog_data['venue group dim key'], geog_data['description']))
    map_remove = dict(zip(geog_data['venue group dim key'], geog_data['Remove']))
    final_df['Description'] = final_df['venue group dim key'].astype(str).str.strip().map(map_desc)
    final_df['Remove'] = final_df['venue group dim key'].astype(str).str.strip().map(map_remove)
    final_df = final_df[final_df['Remove']=='NO']
    
    final_df = final_df.sort_values(by=['Description', 'period_end'], ascending=[True, False])
    
    # Finalize column names
    final_df = final_df.rename(columns={'period': 'MAT', 'VALUE_sum': 'VALUE', 'UNITS_sum': 'UNITS', 'VOLUME1_sum': 'VOLUME1'})
    final_output = final_df[['Description', 'MAT', 'VALUE', 'UNITS', 'VOLUME1']]
    
    return final_output
