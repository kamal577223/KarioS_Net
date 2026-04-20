import pandas as pd

def extract_features(raw_data_list):
    """
    Converts raw packet dicts into a numerical DataFrame for ML.
    """
    df = pd.DataFrame(raw_data_list)
    if df.empty:
        return pd.DataFrame()
    
    # Feature Engineering based on Step 2 of PPT
    # Converting protocols to numeric codes
    df['proto_numeric'] = df['proto'].astype('category').cat.codes
    
    # Selecting key features: Packet Size, Protocol, and Port
    features = df[['size', 'proto_numeric', 'dst_port']]
    return features