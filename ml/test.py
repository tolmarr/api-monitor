import pandas as pd
from pathlib import Path

project_directory = Path(__file__).resolve().parent.parent
df = pd.read_csv(project_directory/"ml"/"data"/"cleaned_data.csv")

print(df.shape)
print(df.columns.tolist())
print(df.isna().sum())