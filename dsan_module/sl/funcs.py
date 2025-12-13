import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from sklearn.metrics import precision_recall_curve
import numpy as np

class SolarRegressor(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1) 
        )

    def forward(self, x):
        return self.net(x)

class BinaryClassifier(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            # nn.Sigmoid() 
        )

    def forward(self, x):
        return self.net(x)
    
class MultiClassifier(nn.Module):
    def __init__(self, input_dim, num_classes):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes),
            # nn.Sigmoid() 
        )

    def forward(self, x):
        return self.net(x)

class SolarDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.float32).unsqueeze(1)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]
        
class MultiDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

def multi_class(X,y):
    from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
    num_classes = len(np.unique(y))
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print("X", X_scaled.shape)
    print("y", y.shape)

    train_loader, val_loader, test_loader = split(X_scaled, y, 2048, MultiDataset, DataLoader)

    model = MultiClassifier(input_dim=X.shape[1], num_classes=num_classes)

    criterion = nn.CrossEntropyLoss()  
    preds, y = train(model, criterion, train_loader, val_loader, test_loader, alpha=0.01)

    preds = preds.reshape(-1, num_classes)

    y_hat = preds.argmax(axis=1)

    acc = accuracy_score(y, y_hat)
    macro_f1 = f1_score(y, y_hat, average="macro")
    micro_f1 = f1_score(y, y_hat, average="micro")
    cm = confusion_matrix(y, y_hat)

    return acc, macro_f1, micro_f1, cm, preds, y


def binary_class(X,y):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print("X", X_scaled.shape)
    print("y", y.shape)

    train_loader, val_loader, test_loader = split(X_scaled, y, 2048, SolarDataset, DataLoader)

    model = BinaryClassifier(input_dim=X.shape[1])

    pos = np.sum(y == 1)
    neg = np.sum(y == 0)
    weight = neg / pos

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    pos_weight = torch.tensor([weight], dtype=torch.float32).to(device)

    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)

    preds, y = train(model, criterion, train_loader, val_loader, test_loader, alpha=0.01)
    
    def f1_max():
    # Define threshold using f1 score optimization
        best_f1 = 0
        best_threshold = 0
        for threshold in np.linspace(0.01, 0.99, 99):
            tp = np.sum((preds >= threshold) & (y == 1))
            fp = np.sum((preds >= threshold) & (y == 0))
            fn = np.sum((preds < threshold) & (y == 1))
            if tp + fp == 0 or tp + fn == 0:
                continue
            precision = tp / (tp + fp)
            recall = tp / (tp + fn)
            f1 = 2 * (precision * recall) / (precision + recall)
            if f1 > best_f1:
                best_threshold = threshold
                best_f1 = f1
        return best_threshold
    

    threshold = f1_max()
    y_hat = (preds >= threshold).astype(int)
    accuracy = np.sum(y_hat == y) / len(y)
    precision = np.sum((y_hat == 1) & (y == 1)) / np.sum(y_hat == 1)
    recall = np.sum((y_hat == 1) & (y == 1)) / np.sum(y == 1)
    f1_score = 2 * (precision * recall) / (precision + recall)

    roc_auc = roc_auc_score(y, preds)

    return accuracy, precision, recall, f1_score, roc_auc, preds, y
    

def regression(X,y):
    y_mean = y.mean()
    y_std = y.std()
    y_norm = (y - y_mean) / y_std

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print("X", X_scaled.shape)
    print("y", y_norm.shape)

    train_loader, val_loader, test_loader = split(X_scaled, y_norm, 2048, SolarDataset, DataLoader)

    model = SolarRegressor(input_dim=X.shape[1])

    preds, y = train(model, nn.MSELoss(), train_loader, val_loader, test_loader)
    rmse = np.sqrt(np.mean((preds - y)**2))
    mae = np.mean(np.abs(preds - y))

    return rmse, mae, preds, y

def train(model, loss_fn, train_loader, val_loader, test_loader, alpha=0.01):   
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=alpha)
    criterion = loss_fn

    num_epochs = 50

    lowest_val_loss = float('inf')
    val_counter = 0

    for epoch in range(num_epochs):
        model.train()
        epoch_loss = 0

        for batch_X, batch_y in train_loader:
            batch_X, batch_y = batch_X.to(device), batch_y.to(device)
            optimizer.zero_grad()
            preds = model(batch_X)
            loss = criterion(preds, batch_y)
            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        # validation stopping
        model.eval()
        val_loss = 0

        # compute validation loss
        with torch.no_grad():
            for batch_X, batch_y in val_loader:
                batch_X, batch_y = batch_X.to(device), batch_y.to(device)
                preds = model(batch_X)
                loss = criterion(preds, batch_y)
                val_loss += loss.item()

        val_loss /= len(val_loader)

        # Validation stopping
        if val_loss < lowest_val_loss:
            lowest_val_loss = val_loss
            val_counter = 0
        else:
            val_counter += 1
            if val_counter >= 3:
                print(f"Early stopping at epoch {epoch+1}")
                break

        print(f"Epoch {epoch+1}/{num_epochs}, Loss: {epoch_loss/len(train_loader):.4f}")
    model.eval()
    
    # use test set for evaluation
    with torch.no_grad():
        preds = []
        actuals = []
        for batch_X, batch_y in test_loader:
            batch_X, batch_y = batch_X.to(device), batch_y.to(device)
            outputs = model(batch_X)
            preds.append(outputs.cpu().numpy())
            actuals.append(batch_y.cpu().numpy())

        preds = np.vstack(preds).flatten()
        y = np.vstack(actuals).flatten()
    return preds, y

def split(X, y, batch_size, Dataset, DataLoader):
    # Split intp 80/20 train vs temp
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Split temp into 50/50 val vs test (10/10 overall)
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42
    )
    train_dataset = Dataset(X_train, y_train)
    val_dataset = Dataset(X_val, y_val)
    test_dataset = Dataset(X_test, y_test)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, num_workers=4, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, num_workers=4, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, num_workers=4, shuffle=False)

    return train_loader, val_loader, test_loader
