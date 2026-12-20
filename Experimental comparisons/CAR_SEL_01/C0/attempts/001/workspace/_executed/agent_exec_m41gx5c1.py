from PIL import Image
import os,pandas as pd
out=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(out,'mapped_values.csv'),dtype={'GEOID':str}); print(Image.open(os.path.join(out,'miami_income_map.png')).size);print(df.columns.tolist(),len(df),df.map_class.value_counts(dropna=False).to_dict());print(df.head(2).to_string(index=False))