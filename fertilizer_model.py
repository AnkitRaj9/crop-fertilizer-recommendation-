
# Importing libraries
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import warnings
warnings.filterwarnings('ignore')
# New additions for stacking
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from xgboost import XGBClassifier           # pip install xgboost
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn import metrics
import joblib
  # Now load the dataset 
data = pd.read_csv('data_core.csv')
data.head()
data.info()

# Changing the column names
data.rename(columns={
    'Humidity ': 'Humidity',
    'Soil Type': 'Soil_Type',
    'Crop Type': 'Crop_Type',
    'Fertilizer Name': 'Fertilizer'
}, inplace=True)

# Checking unique values
data.nunique()

# Checking for null values
data.isna().sum()
#Checking unique values in categorical columns
data['Fertilizer'].unique()
data['Crop_Type'].unique()

# Statistical parameters
data.describe(include='all')

# Visualize class distribution
plt.figure(figsize=(13, 5))
sns.set(style="whitegrid")
sns.countplot(data=data, x='Crop_Type')
plt.title('Count Plot for Crop_Type')
plt.xlabel('Crop_Type')
plt.ylabel('Count')
plt.show()

# First 4 crop types
part1_data = data[data['Crop_Type'].isin(data['Crop_Type'].value_counts().index[:4])]
plt.figure(figsize=(10, 4))
sns.set(style="whitegrid")
sns.countplot(data=part1_data, x='Crop_Type', hue='Fertilizer', width=0.8, palette='Set2')
plt.title('First 4 Crop Types')
plt.xlabel('Crop_Type')
plt.ylabel('Count')
plt.legend(title='Fertilizer')
plt.xticks(rotation=45, horizontalalignment='right')
plt.tight_layout()
plt.show()

# Next 4 crop types
part2_data = data[data['Crop_Type'].isin(data['Crop_Type'].value_counts().index[4:8])]
plt.figure(figsize=(8, 4))
sns.set(style="whitegrid")
sns.countplot(data=part2_data, x='Crop_Type', hue='Fertilizer', width=0.8, palette='Set2')
plt.title('Next 4 Crop Types')
plt.xlabel('Crop_Type')
plt.ylabel('Count')
plt.legend(title='Fertilizer')
plt.xticks(rotation=45, horizontalalignment='right')
plt.tight_layout()
plt.show()

# Remaining crop types
part3_data = data[data['Crop_Type'].isin(data['Crop_Type'].value_counts().index[8:13])]
plt.figure(figsize=(8, 4))
sns.set(style="whitegrid")
sns.countplot(data=part3_data, x='Crop_Type', hue='Fertilizer', width=0.8, palette='Set2')
plt.title('Remaining Crop Types')
plt.xlabel('Crop_Type')
plt.ylabel('Count')
plt.legend(title='Fertilizer')
plt.xticks(rotation=45, horizontalalignment='right')
plt.tight_layout()
plt.show()

# Heatmap for Correlation Analysis
sns.heatmap(data.select_dtypes(include='number').corr(), annot=True)
plt.show()



# ENCODING CATEGORICAL VARIABLES for soil type, crop type, and fertilizer is necessary because machine learning algorithms typically require numerical input. Label encoding converts categorical labels into a numerical format, allowing the model to process and learn from the data effectively.
# Encoding Soil Type
encode_soil = LabelEncoder()
data.Soil_Type = encode_soil.fit_transform(data.Soil_Type)
Soil_Type = pd.DataFrame(
    zip(encode_soil.classes_, encode_soil.transform(encode_soil.classes_)),
    columns=['Original', 'Encoded']
).set_index('Original')
print(Soil_Type)

# Encoding Crop Type
encode_crop = LabelEncoder()
data.Crop_Type = encode_crop.fit_transform(data.Crop_Type)
Crop_Type = pd.DataFrame(
    zip(encode_crop.classes_, encode_crop.transform(encode_crop.classes_)),
    columns=['Original', 'Encoded']
).set_index('Original')
print(Crop_Type)

# Encoding Fertilizer
encode_ferti = LabelEncoder()
data.Fertilizer = encode_ferti.fit_transform(data.Fertilizer)
Fertilizer = pd.DataFrame(
    zip(encode_ferti.classes_, encode_ferti.transform(encode_ferti.classes_)),
    columns=['Original', 'Encoded']
).set_index('Original')
print(Fertilizer)



# TRAIN TEST SPLIT

x_train, x_test, y_train, y_test = train_test_split(
    data.drop('Fertilizer', axis=1),
    data.Fertilizer,
    test_size=0.2,
    random_state=1
)
print('Shape of Splitting :')
print('x_train = {}, y_train = {}, x_test = {}, y_test = {}'.format(
    x_train.shape, y_train.shape, x_test.shape, y_test.shape))




# SCALING - Applied once for all models 

norm = MinMaxScaler()
x_train_scaled = norm.fit_transform(x_train)
x_test_scaled  = norm.transform(x_test)

# Lists to store accuracy for comparison chart
acc   = []   # Test accuracy
acc1  = []   # Train accuracy
model_names = []

# MODEL 1: DECISION TREE
ds = DecisionTreeClassifier(criterion="entropy", random_state=2, max_depth=5)
ds.fit(x_train_scaled, y_train)

test_pred_dt  = ds.predict(x_test_scaled)
train_pred_dt = ds.predict(x_train_scaled)

test_acc_dt  = metrics.accuracy_score(y_test, test_pred_dt)
train_acc_dt = metrics.accuracy_score(y_train, train_pred_dt)

acc.append(test_acc_dt)
acc1.append(train_acc_dt)
model_names.append('Decision Tree')

print("Decision Tree Test Accuracy  :", test_acc_dt  * 100)
print("Decision Tree Train Accuracy :", train_acc_dt * 100)
print(classification_report(y_test, test_pred_dt))

# MODEL 2: NAIVE BAYES
NaiveBayes = GaussianNB()
NaiveBayes.fit(x_train_scaled, y_train)

test_pred_nb  = NaiveBayes.predict(x_test_scaled)
train_pred_nb = NaiveBayes.predict(x_train_scaled)

test_acc_nb  = metrics.accuracy_score(y_test, test_pred_nb)
train_acc_nb = metrics.accuracy_score(y_train, train_pred_nb)

acc.append(test_acc_nb)
acc1.append(train_acc_nb)
model_names.append('Naive Bayes')

print("Naive Bayes Test Accuracy  :", test_acc_nb  * 100)
print("Naive Bayes Train Accuracy :", train_acc_nb * 100)
print(classification_report(y_test, test_pred_nb))

# MODEL 3: SVM
SVM = SVC(kernel='poly', degree=3, C=1, probability=True)  # probability=True needed for stacking
SVM.fit(x_train_scaled, y_train)

test_pred_svm  = SVM.predict(x_test_scaled)
train_pred_svm = SVM.predict(x_train_scaled)

test_acc_svm  = metrics.accuracy_score(y_test, test_pred_svm)
train_acc_svm = metrics.accuracy_score(y_train, train_pred_svm)

acc.append(test_acc_svm)
acc1.append(train_acc_svm)
model_names.append('SVM')

print("SVM Test Accuracy  :", test_acc_svm  * 100)
print("SVM Train Accuracy :", train_acc_svm * 100)
print(classification_report(y_test, test_pred_svm))

# MODEL 4: LOGISTIC REGRESSION
LogReg = LogisticRegression(random_state=2, max_iter=1000)
LogReg.fit(x_train_scaled, y_train)

test_pred_log  = LogReg.predict(x_test_scaled)
train_pred_log = LogReg.predict(x_train_scaled)

test_acc_log  = metrics.accuracy_score(y_test, test_pred_log)
train_acc_log = metrics.accuracy_score(y_train, train_pred_log)

acc.append(test_acc_log)
acc1.append(train_acc_log)
model_names.append('Logistic Regression')

print("Logistic Regression Test Accuracy  :", test_acc_log  * 100)
print("Logistic Regression Train Accuracy :", train_acc_log * 100)
print(classification_report(y_test, test_pred_log))

# MODEL 5: RANDOM FOREST

RF = RandomForestClassifier(n_estimators=20, random_state=0)
RF.fit(x_train_scaled, y_train)

test_pred_rf  = RF.predict(x_test_scaled)
train_pred_rf = RF.predict(x_train_scaled)

test_acc_rf  = metrics.accuracy_score(y_test, test_pred_rf)
train_acc_rf = metrics.accuracy_score(y_train, train_pred_rf)

acc.append(test_acc_rf)
acc1.append(train_acc_rf)
model_names.append('Random Forest')

print("Random Forest Test Accuracy  :", test_acc_rf  * 100)
print("Random Forest Train Accuracy :", train_acc_rf * 100)
print(classification_report(y_test, test_pred_rf))

# MODEL 6: STACKING CLASSIFIER  ⭐ NEW

# Level 0: Base models
base_models = [
    ('rf',  RandomForestClassifier(n_estimators=20,  random_state=0)),
    ('xgb', XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')),
    ('svm', SVC(kernel='poly', degree=3, C=1, probability=True)),
    ('dt',  DecisionTreeClassifier(criterion="entropy", random_state=2, max_depth=5)),
    ('nb',  GaussianNB())
]

# Level 1: Meta-model
meta_model = LogisticRegression(random_state=42, max_iter=1000)

# Build stacking classifier
stacking_model = StackingClassifier(
    estimators=base_models,
    final_estimator=meta_model,
    cv=5                          # 5-fold cross validation prevents overfitting
)

# Train
print("Training Stacking model... please wait (~2-3 mins)")
stacking_model.fit(x_train_scaled, y_train)

# Predictions
test_pred_stack  = stacking_model.predict(x_test_scaled)
train_pred_stack = stacking_model.predict(x_train_scaled)

# Accuracy
test_acc_stack  = metrics.accuracy_score(y_test,  test_pred_stack)
train_acc_stack = metrics.accuracy_score(y_train, train_pred_stack)

acc.append(test_acc_stack)
acc1.append(train_acc_stack)
model_names.append('Stacking')

print(f"Stacking Test Accuracy  : {test_acc_stack  * 100:.2f}%")
print(f"Stacking Train Accuracy : {train_acc_stack * 100:.2f}%")
print(classification_report(y_test, test_pred_stack))

# CROSS VALIDATION

print("\n--- Cross Validation Scores ---")
for clf, name in zip(
    [RF, LogReg, SVM, NaiveBayes, ds, stacking_model],
    ['RF', 'LogReg', 'SVM', 'NaiveBayes', 'Decision Tree', 'Stacking']
):
    score = cross_val_score(clf, x_train_scaled, y_train, cv=5)
    print(f"Cross-validation score of {name}: {score} | Mean: {score.mean():.4f}")



# ACCURACY COMPARISON BAR CHART

plt.figure(figsize=[12, 6], dpi=100)
plt.title('Accuracy Comparison (All Models + Stacking)')
plt.xlabel('Accuracy')
plt.ylabel('Algorithm')
sns.barplot(x=acc, y=model_names, palette='dark')
plt.xlim(0, 1.1)
plt.show()



# SAVE ALL MODELS AND ENCODERS

joblib.dump(stacking_model, 'fertilizer_crop_model.joblib')   # Main stacking model
joblib.dump(norm,           'fertilizer_scaler.joblib')        # Scaler
joblib.dump(encode_ferti,   'fertilizer_label_encoder.joblib') # Fertilizer encoder
joblib.dump(encode_crop,    'fertilizer_crop_encoder.joblib')  # Crop encoder
joblib.dump(encode_soil,    'fertilizer_soil_encoder.joblib')  # Soil encoder

print("✅ Stacking model, scaler, and all encoders saved successfully!")

# MAKE PREDICTIONS


# Load saved model and scaler
loaded_model  = joblib.load('fertilizer_crop_model.joblib')
loaded_scaler = joblib.load('fertilizer_scaler.joblib')

# Example input: [Temperature, Humidity, Moisture, Soil_Type, Crop_Type, Nitrogen, Potassium, Phosphorous]
example_input = np.array([[34, 67, 62, 0, 1, 7, 0, 30]])

# Scale the input
example_scaled = loaded_scaler.transform(example_input)

# Predict
predicted_encoded    = loaded_model.predict(example_scaled)
predicted_fertilizer = encode_ferti.inverse_transform(predicted_encoded)

print(' Recommended Fertilizer:', predicted_fertilizer[0])