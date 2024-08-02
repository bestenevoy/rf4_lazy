from __future__ import print_function

import glob
import os
import random

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
# from linformer import Linformer
from sklearn.model_selection import train_test_split
from torch.optim.lr_scheduler import StepLR
from torch.utils.data import DataLoader, Dataset
# from tqdm.notebook import tqdm
from tqdm import tqdm
from vit_pytorch.vivit import ViT
from torchvision import transforms
from PIL import ImageGrab
# import time
from PIL import Image
# from src.window import Window
# %matplotlib inline
# from vit_pytorch.efficient import ViT


print(f"Torch: {torch.__version__}")

def seed_everything(seed):
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True

# LOAD DATA

def load_images_from_folder(folder, num_images=10):
    images = []
    # Get list of files in folder
    files = os.listdir(folder)
    # Sort files to ensure they are in order
    files.sort(key=lambda x: int(x.split('.')[0]))
    # Select the last `num_images` files
    selected_files = files[-num_images:]
    transform = transforms.ToTensor()
    for filename in selected_files:
        img_path = os.path.join(folder, filename)
        if os.path.isfile(img_path):
            # img = Image.open(img_path)
            img = Image.open(img_path).convert('RGB')  # Ensure the image is in RGB format
            img_tensor = transform(img)
            images.append(img_tensor)

    return torch.stack(images)


class FishDataset(Dataset):
    def __init__(self, file_list):
        self.file_list = file_list

    def __len__(self):
        self.filelength = len(self.file_list)
        return self.filelength

    def __getitem__(self, idx):
        video_path = self.file_list[idx]
        video = load_images_from_folder(video_path)
        video = video.permute(1, 0, 2, 3) 
        label = int(video_path.split("_")[-1])

        return video, label


class ScreenCaptureDataset(Dataset):
    def __init__(self, window, num_frames=10, image_size=(161, 161)):
        self.window = window
        self.num_frames = num_frames
        self.image_size = image_size
        self.image_list = []
        self.transform = transforms.ToTensor()
    
    def test(self):
        """显示截取的图像"""
        x,y = self.window.parse_abs_pos((568,559))
        img = ImageGrab.grab(bbox=(x,y, x+161, y+161))  # 自定义捕获区域
        # img.show()
        plt.imshow(img)
        plt.show()    
    def capture_screen(self):
        """截取屏幕图像并返回"""
        x,y = self.window.parse_abs_pos((568,559))
        img = ImageGrab.grab(bbox=(x,y, x+161, y+161))  # 自定义捕获区域
        img = img.resize(self.image_size)  # 调整图像大小
        img = img.convert('RGB')  # 确保图像为 RGB 格式
        return img

    def update_image_list(self, img=None):
        """更新图像列表"""
        if not img:
            img = self.capture_screen()
        img_tensor = self.transform(img)
        self.image_list.append(img_tensor)
        if len(self.image_list) > self.num_frames:
            self.image_list.pop(0)  # 保持最新的 num_frames 帧

    def get_tensor(self):
        """获取图像列表的张量"""
        if len(self.image_list) < self.num_frames:
            while len(self.image_list) < self.num_frames:
                self.image_list.append(self.image_list[0])  # 重复最旧的图像

        # 将图像列表转换为 PyTorch 张量并调整维度
        img_tensor = torch.stack(self.image_list)
        img_tensor = img_tensor.permute(1, 0, 2, 3)  # 转换为 (通道数, 帧数, 高, 宽)
        return img_tensor

    def get_item(self, img):
        self.update_image_list(img)
        video_tensor = self.get_tensor()
        return video_tensor

    def __len__(self):
        return 1  # 因为这是一个实时数据集，所以长度为 1

    def __getitem__(self, idx):
        self.update_image_list()
        video_tensor = self.get_tensor()
        return video_tensor


model = ViT(
    image_size = 161,          # image size
    frames = 10,               # number of frames
    image_patch_size = 23,     # image patch size
    frame_patch_size = 2,      # frame patch size
    num_classes = 2,
    dim = 1024,
    spatial_depth = 6,         # depth of the spatial transformer
    temporal_depth = 8,        # depth of the temporal transformer
    heads = 8,
    mlp_dim = 2048
)


def trian(model):

    # Training settings
    batch_size = 2
    epochs = 30
    lr = 3e-5
    gamma = 0.2
    seed = 1024
    device = 'cuda'

    seed_everything(seed)
    train_dir = 'datasets/train'
    test_dir = 'datasets/test'

    train_list = glob.glob(train_dir + '/*')
    test_list = glob.glob(test_dir + '/*')
    # test_list = glob.glob(os.path.join(test_dir, '*.jpg'))

    print(f"Train Data: {len(train_list)}")
    print(f"Test Data: {len(test_list)}")

    labels = [path.split('_')[-1] for path in train_list]

    train_list, valid_list = train_test_split(train_list, 
                                            test_size=0.2,
                                            stratify=labels,
                                            random_state=seed)

    print(f"Train Data: {len(train_list)}")
    print(f"Validation Data: {len(valid_list)}")
    print(f"Test Data: {len(test_list)}")
    train_data = FishDataset(train_list)
    valid_data = FishDataset(valid_list)
    # test_data = FishDataset(test_list)

    train_loader = DataLoader(dataset = train_data, batch_size=batch_size, shuffle=True )
    valid_loader = DataLoader(dataset = valid_data, batch_size=batch_size, shuffle=True)

    model = model.to(device)
    # loss function
    criterion = nn.CrossEntropyLoss()
    # optimizer
    optimizer = optim.Adam(model.parameters(), lr=lr)
    # scheduler
    scheduler = StepLR(optimizer, step_size=1, gamma=gamma)

    best_val_loss = float('inf')  # 初始设为无穷大
    best_val_acc = 0.8571  # 初始设为无穷大
    model_path_name = 'best_float_model_10fps_01_low_loss'  # 保存模型的路径
    for epoch in range(epochs):
        epoch_loss = 0
        epoch_accuracy = 0

        for data, label in tqdm(train_loader):
            data = data.to(device)
            label = label.to(device)
            # print('label', label)
            output = model(data)
            loss = criterion(output, label)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            scheduler.step()
            acc = (output.argmax(dim=1) == label).float().mean()
            epoch_accuracy += acc / len(train_loader)
            epoch_loss += loss / len(train_loader)

        with torch.no_grad():
            epoch_val_accuracy = 0
            epoch_val_loss = 0
            for data, label in valid_loader:
                data = data.to(device)
                label = label.to(device)

                val_output = model(data)
                val_loss = criterion(val_output, label)

                acc = (val_output.argmax(dim=1) == label).float().mean()
                epoch_val_accuracy += acc / len(valid_loader)
                epoch_val_loss += val_loss / len(valid_loader)
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    torch.save(model.state_dict(), f"./models/{model_path_name}_loss_{int(best_val_loss*1000)}_acc_{int(acc*100)}.pth")
                    print(f'Saved best model with loss: {best_val_loss:.4f}')
        # 如果当前验证损失小于最佳验证损失，则保存模型
        # if epoch_val_accuracy > best_val_acc:
        #     best_val_acc = epoch_val_accuracy
        #     torch.save(model.state_dict(), model_path)
        #     print(f'Saved best model with acc: {best_val_acc:.4f}')
        print(
            f"Epoch : {epoch+1} - loss : {epoch_loss:.4f} - acc: {epoch_accuracy:.4f} - val_loss : {epoch_val_loss:.4f} - val_acc: {epoch_val_accuracy:.4f}\n"
        )


class FloatRodDetect(object):
    def __init__(self, model_path='./best_float_model_10fps_01_low_loss_2.pth', rf4_window=None):
        model.load_state_dict(torch.load(model_path))
        model.eval()  # 将模型设为评估模式
        self.rf4_window = rf4_window
        self.float_data = ScreenCaptureDataset(rf4_window)
            # Training settings

    def is_hook(self, img):
        device = 'cuda'
        data = self.float_data.get_data(img)
        data_stream_item = data.unsqueeze(0)
        data_stream_item = data_stream_item.to(device)
        pred = model(data_stream_item).to('cpu')
        return torch.argmax(pred).item()
