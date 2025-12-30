import torch
from torch.utils.data import DataLoader
from torchvision.datasets import MNIST
from torch import nn, optim
from torch.autograd import Variable
from torchvision import transforms
from tqdm import tqdm  # 用于训练进度条

# 定义 CNN
class CNN(nn.Module):
    def __init__(self):
        super(CNN, self).__init__()
        self.layer1 = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3),
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True)
        )
        self.layer2 = nn.Sequential(
            nn.Conv2d(16, 32, kernel_size=3),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )
        self.layer3 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True)
        )
        self.layer4 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )
        self.fc = nn.Sequential(
            nn.Linear(128 * 4 * 4, 1024),
            nn.ReLU(inplace=True),
            nn.Linear(1024, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, 10)
        )

    def forward(self, x):
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        return x

# 数据预处理
data_tf = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize([0.5], [0.5])
])

# 下载数据
train_set = MNIST('./data', train=True, transform=data_tf, download=True)
test_set = MNIST('./data', train=False, transform=data_tf, download=True)
train_data = DataLoader(train_set, batch_size=64, shuffle=True)
test_data = DataLoader(test_set, batch_size=128, shuffle=False)

# 初始化网络
net = CNN()
criterion = nn.CrossEntropyLoss()
optimizer = optim.SGD(net.parameters(), lr=0.1)
nums_epoch = 3

# 训练
losses, acces, eval_losses, eval_acces = [], [], [], []

for epoch in range(nums_epoch):
    train_loss, train_acc = 0, 0
    net.train()
    train_loop = tqdm(train_data, desc=f'Epoch {epoch+1}/{nums_epoch}', ncols=100)
    for img, label in train_loop:
        img, label = Variable(img), Variable(label)
        out = net(img)
        loss = criterion(out, label)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss += loss.item()
        _, pred = out.max(1)
        train_acc += (pred == label).sum().item() / img.size(0)

        train_loop.set_postfix(loss=loss.item())

    losses.append(train_loss / len(train_data))
    acces.append(train_acc / len(train_data))

    # 测试
    eval_loss, eval_acc = 0, 0
    net.eval()
    with torch.no_grad():
        for img, label in test_data:
            img, label = Variable(img), Variable(label)
            out = net(img)
            loss = criterion(out, label)
            eval_loss += loss.item()
            _, pred = out.max(1)
            eval_acc += (pred == label).sum().item() / img.size(0)

    eval_losses.append(eval_loss / len(test_data))
    eval_acces.append(eval_acc / len(test_data))

    print(f'\n✅ Epoch {epoch + 1} 训练损失: {train_loss / len(train_data):.4f}, '
          f'训练准确率: {train_acc / len(train_data):.4f} | '
          f'测试损失: {eval_loss / len(test_data):.4f}, '
          f'测试准确率: {eval_acc / len(test_data):.4f}')
# 保存模型
torch.save(net.state_dict(), 'cnn_mnist.pth')
