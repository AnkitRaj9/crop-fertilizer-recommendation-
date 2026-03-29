import numpy as np
import pandas as pd 
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, StackingClassifier  # Added StackingClassifier
from sklearn.linear_model import LogisticRegression                       # Added for meta-model
from sklearn.svm import SVC                                               # Added SVM
from xgboost import XGBClassifier                                         # Added XGBoost
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix, ConfusionMatrixDisplay
import joblib
import pickle

#Now load the dataset 
df=pd.read_csv('Crop_recommendation.csv')
print(df.head())

#Perform EDA
print(df.describe())
print(df.isnull().sum())
print(df['label'].value_counts())# Check class distribution or the number of samples for each crop type

# Visualize class distribution or the number of samples for each crop type
plt.figure(figsize=(15,6))
sns.countplot(data=df, x='label')
plt.xticks(rotation=90)
plt.title('Class Distribution of Crops')
plt.show()

"""Data Preprocessing"""

"""Encode Labels and Scale Features
"""

# Encode labels using LabelEncoder:- it converts categorical labels (crop names) into numerical format which is required for machine learning algorithms.
le = LabelEncoder()
df['label'] = le.fit_transform(df['label'])

# Separate features and target variable from the dataset. X contains all the feature columns (N, P, K, temperature, humidity, ph, rainfall) and y contains the target variable (label).
X = df.drop(columns=['label'])
y = df['label']

# Feature scaling is performed using StandardScaler to standardize the features by removing the mean and scaling to unit variance. This is important for many machine learning algorithms to perform well.
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

"""Split the Data"""

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)


#Now  ensemble stacking applying 
# 1. Define base models (Level 0)
base_models = [
    ('rf',  RandomForestClassifier(n_estimators=100, random_state=42)),
    ('xgb', XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')),
    ('svm', SVC(probability=True, random_state=42))
]

# 2: Define meta-model (Level 1)
meta_model = LogisticRegression(random_state=42)

#  3: Build the stacking classifier
model = StackingClassifier(
    estimators=base_models,
    final_estimator=meta_model,
    cv=5  # 5-fold cross validation to prevent overfitting
)

#  4: Train it 
print("Training stacking model... please wait")
model.fit(X_train, y_train)

# Step 5: Predictions
y_pred = model.predict(X_test)

# Now evaluate the model's performance using classification report, accuracy score, and confusion matrix. The classification report provides precision, recall, f1-score for each class, while the accuracy score gives the overall accuracy of the model. The confusion matrix is visualized to understand the performance of the model in terms of true positives, true negatives, false positives, and false negatives for each class.
print(classification_report(y_test, y_pred))
print('Stacking Accuracy:', accuracy_score(y_test, y_pred))

cm = confusion_matrix(y_test, y_pred)
ConfusionMatrixDisplay(cm, display_labels=le.classes_).plot(xticks_rotation='vertical')
plt.title('Confusion Matrix - Stacking Model')
plt.show()
"""Save and Load the Model"""
# Save stacking model
joblib.dump(model, 'stacked_crop_model.joblib')

# Save scaler and label encoder (unchanged)
joblib.dump(scaler, 'scaler.joblib')
joblib.dump(le, 'label_encoder.joblib')

print("Stacking model, scaler, and label encoder saved!")
# Example input: [N, P, K, temperature, humidity, ph, rainfall]
example_input = np.array([[50, 33, 93, 50.87, 10.00, 5.50, 110.93]])

# Scale input
example_input_scaled = scaler.transform(example_input)

# Load and predict
loaded_model = joblib.load('stacked_crop_model.joblib')
predicted_class = loaded_model.predict(example_input_scaled)
predicted_crop = le.inverse_transform(predicted_class)

print('Recommended Crop:', predicted_crop[0])