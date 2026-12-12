import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

url = "https://raw.githubusercontent.com/urwithajit9/ClaMP/master/dataset/ClaMP_Integrated-5184.csv"
df = pd.read_csv(url)
df['has_packer'] = (df['packer_type'] != 'NoPacker').astype(int)

FEATURES = ['filesize', 'E_file', 'E_text', 'SizeOfCode', 'NumberOfSections', 'CheckSum', 'has_packer']
X_train, X_test, y_train, y_test = train_test_split(
    df[FEATURES], df['class'], test_size=0.20, random_state=42, stratify=df['class']
)

modelo = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler()),
    ('clf', RandomForestClassifier(n_estimators=200, max_depth=None, random_state=42, n_jobs=-1))
])

modelo.fit(X_train, y_train)
joblib.dump(modelo, 'modelo_malware.joblib')
print("✅ modelo_malware.joblib regenerado con tu versión local de scikit-learn.")
