from __future__ import print_function

import glob
import os
import random

import dxcam
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
# from linformer import Linformer
from sklearn.model_selection import train_test_split
# from torch.optim.lr_scheduler import StepLR
from torch.utils.data import DataLoader, Dataset
from tqdm import tqdm
from vit_pytorch.vivit import ViT
from torchvision import transforms
from PIL import ImageGrab
from PIL import Image

from utils import load_config

config = load_config()
print(f"Torch: {torch.__version__}")
device = "cuda" if torch.cuda.is_available() else "cpu"


def normalizeCvImage(image_cv, device):
    image = torch.from_numpy(image_cv).to(device)
    image = image.permute(2, 0, 1)
    image = (image - 127.5) / 127.5
    return image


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
    res = []

    # Get list of files in folder
    files = os.listdir(folder)
    label = folder.split('_')[-1]
    print(folder, label)
    # Sort files to ensure they are in order
    files.sort(key=lambda x: int(x.split('.')[0]))

    transform = transforms.ToTensor()

    # Select the last `num_images` files for positive samples
    positive_images = []
    positive_files = files[-num_images:]
    for filename in positive_files:
        img_path = os.path.join(folder, filename)
        img = Image.open(img_path).convert('RGB')  # Ensure the image is in RGB format
        img_tensor = transform(img)  # Convert image to tensor and normalize to [0, 1]
        positive_images.append(img_tensor)  # Append the image tensor with label 1 for positive samples

    while len(positive_images) < num_images:
        positive_images.insert(0, positive_images[0])

    res.append((torch.stack(positive_images), int(label)))

    negative_images = []
    # If folder label is 1, select the next `num_images` files for negative samples
    if folder.endswith('_1'):
        negative_files = files[-(num_images*2):-num_images]
        if len(negative_files) < num_images:
            return res
        for filename in negative_files:
            img_path = os.path.join(folder, filename)
            img = Image.open(img_path).convert('RGB')  # Ensure the image is in RGB format
            img_tensor = transform(img)  # Convert image to tensor and normalize to [0, 1]
            negative_images.append(img_tensor)  # Append the image tensor with label 0 for negative samples

        res.append((torch.stack(negative_images), 0))
    return res


def generate_training_data(root_folder, num_images=10):
    training_data = []

    # List all subfolders in the root folder
    subfolders = [f.path for f in os.scandir(root_folder) if f.is_dir()]

    for subfolder in subfolders:
        images = load_images_from_folder(subfolder, num_images)
        training_data.extend(images)

    # Separate images and labels
    images, labels = zip(*training_data)
    images = torch.stack(images)
    # Change shape to (channels, frames, height, width)
    # images = images.permute(1, 0, 2, 3)  # Assumes input shape is (batch_size, channels, height, width)
    idx = [i for i in range(len(images))]
    return images, labels, idx


def load_images_from_folder1(folder, num_images=10):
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
    while len(images) < num_images:
        images.insert(0, images[0])
    return torch.stack(images)


class FishDataset(Dataset):
    def __init__(self, file_list, images, labels):
        self.file_list = file_list
        self.images = images
        self.labels = labels

    def __len__(self):
        self.filelength = len(self.file_list)
        return self.filelength

    def __getitem__(self, idx):
        video = self.images[self.file_list[idx]]
        # video = load_images_from_folder(video_path)
        video = video.permute(1, 0, 2, 3)
        label = self.labels[idx]

        return video, label


class FishDataset1(Dataset):
    def __init__(self, file_list):
        self.file_list = file_list

    def __len__(self):
        self.filelength = len(self.file_list)
        return self.filelength

    def __getitem__(self, idx):
        video_path = self.file_list[idx]
        video = load_images_from_folder1(video_path, num_images=config['float_ai']['frames'])
        video = video.permute(1, 0, 2, 3)
        label = int(video_path.split("_")[-1])

        return video, label


class FloatSteamDataset(Dataset):
    def __init__(self, window, region=[], num_frames=config['float_ai']['frames'], image_size=(161, 161)):
        self.window = window
        self.num_frames = num_frames
        self.image_size = image_size
        self.image_list = []
        self.region = region
        self.transform = transforms.ToTensor()
        self.cam = dxcam.create()

    def start(self):
        x, y = self.window.parse_abs_pos(self.region)
        bbox = (x, y, x+161, y+161)
        self.cam.start(target_fps=self.num_frames, region=bbox)

    def stop(self):
        self.cam.stop()

    def test(self):
        """显示截取的图像"""
        x, y = self.window.parse_abs_pos(self.region)
        img = ImageGrab.grab(bbox=(x, y, x+161, y+161))  # 自定义捕获区域
        # img.show()
        plt.imshow(img)
        plt.show()

    def capture_screen(self):
        """截取屏幕图像并返回"""
        x, y = self.window.parse_abs_pos(self.region)
        img = ImageGrab.grab(bbox=(x, y, x+161, y+161))  # 自定义捕获区域
        img = img.resize(self.image_size)  # 调整图像大小
        img = img.convert('RGB')  # 确保图像为 RGB 格式
        return img

    def update_image_list(self, img=None):
        """更新图像列表"""
        frame = self.cam.get_latest_frame()
        img_tensor = normalizeCvImage(frame, device=device)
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

    def clear_imgs(self):
        self.image_list = []

    def __len__(self):
        return 1  # 因为这是一个实时数据集，所以长度为 1

    def __getitem__(self, idx):
        self.update_image_list()
        video_tensor = self.get_tensor()
        return video_tensor


model = ViT(
    image_size=161,          # image size
    frames=config['float_ai']['frames'],               # number of frames
    image_patch_size=23,     # image patch size
    frame_patch_size=2,      # frame patch size
    num_classes=2,
    dim=1024,
    spatial_depth=6,         # depth of the spatial transformer
    temporal_depth=6,        # depth of the temporal transformer
    heads=8,
    mlp_dim=2048
)


def trian(model, mode="train", test_id=1):

    # Training settings
    batch_size = 2
    epochs = 30
    lr = 3e-5
    # gamma = 0.2
    seed = 1024
    device = 'cuda'

    seed_everything(seed)
    train_dir = 'datasets/train'
    test_dir = 'datasets/test'
    # images, labels, idx = generate_training_data(train_dir, num_images=config['float_ai']['frames'])
    train_list = glob.glob(train_dir + '/*')
    test_list = glob.glob(test_dir + '/*')
    # test_list = glob.glob(os.path.join(test_dir, '*.jpg'))

    print(f"Train Data: {len(train_list)}")
    print(f"Test Data: {len(test_list)}")

    labels = [int(path.split('_')[-1]) for path in train_list]
    print('sum(labels) / len(labels)', sum(labels) / len(labels))

    # train_list, valid_list = train_test_split(idx,
    #                                         test_size=0.2,
    #                                         stratify=labels,
    #                                         random_state=seed)

    train_list, valid_list = train_test_split(
        train_list,
        test_size=0.2,
        stratify=labels,
        random_state=seed
    )

    print(f"Train Data: {len(train_list)}")
    print(f"Validation Data: {len(valid_list)}")
    print(f"Test Data: {len(test_list)}")
    # train_data = FishDataset(train_list, images, labels)
    # valid_data = FishDataset(valid_list, images, labels)
    # test_data = FishDataset(test_list, images,labels)
    train_data = FishDataset1(train_list)
    valid_data = FishDataset1(valid_list)
    test_data = FishDataset1(test_list)

    train_loader = DataLoader(dataset=train_data, batch_size=batch_size, shuffle=True)
    valid_loader = DataLoader(dataset=valid_data, batch_size=batch_size, shuffle=True)

    model = model.to(device)
    # loss function
    criterion = nn.CrossEntropyLoss()
    # optimizer
    optimizer = optim.Adam(model.parameters(), lr=lr)
    # scheduler
    # scheduler = StepLR(optimizer, step_size=1, gamma=gamma)

    best_val_loss = float('inf')  # 初始设为无穷大
    # best_val_acc = 0.8571  # 初始设为无穷大
    model_path_name = f'best_float_model_aug_samples_200_{config["float_ai"]["frames"]}fps_01_low_loss'  # 保存模型的路径
    if mode == 'train':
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
                # scheduler.step()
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

            if epoch > 8 and epoch_val_loss < best_val_loss:
                best_val_loss = epoch_val_loss
                torch.save(model.state_dict(), f"./models/{model_path_name}_loss_{int(best_val_loss*1000)}_acc_{int(epoch_val_accuracy*100)}.pth")
                print(f'Saved best model with loss: {best_val_loss:.4f}')
            # 如果当前验证损失小于最佳验证损失，则保存模型
            # if epoch_val_accuracy > best_val_acc:
            #     best_val_acc = epoch_val_accuracy
            #     torch.save(model.state_dict(), model_path)
            #     print(f'Saved best model with acc: {best_val_acc:.4f}')
            print(
                f"Epoch : {epoch+1} - loss : {epoch_loss:.4f} - acc: {epoch_accuracy:.4f} - val_loss : {epoch_val_loss:.4f} - val_acc: {epoch_val_accuracy:.4f}\n"
            )

    model_name = input('输入模型名称:>') if not mode else mode
    model.load_state_dict(torch.load(f'./models/{model_name}.pth'))
    model.eval()  # 将模型设为评估模式

    data, label = test_data[test_id]
    # data, label = train_data[4]
    data = data.unsqueeze(0)
    data = data.to(device)
    pred = model(data).to('cpu')
    print('pred', torch.argmax(pred).item())
    print('label', label)


class FloatRodDetect(object):
    def __init__(self, region=[], model_path='./models/best_float_model_10fps_01_height_acc.pth', rf4_window=None):
        """
        初始化FloatRodDetect对象
        
        Args:
            region (list): 检测区域的坐标列表，默认为空
            model_path (str): 模型文件路径，默认为'./models/best_float_model_10fps_01_height_acc.pth'
            rf4_window: RF4窗口对象，默认为None
        """
        model.load_state_dict(torch.load(model_path))
        self.model = model.to('cuda')
        self.rf4_window = rf4_window
        self.running = False
        self.float_data = FloatSteamDataset(rf4_window, region=region, num_frames=config['float_ai']['frames'])
        # Training settings
        model.eval()  # 将模型设为评估模式

    def start(self):
        if not self.running:
            self.float_data.start()
            self.running = True

    def stop(self):
        if self.running:
            self.float_data.stop()
            self.running = False

    def is_hook(self, img=None):
        data = self.float_data.get_item(img)
        data_stream_item = data.unsqueeze(0)
        # data_stream_item = data_stream_item.to(device)
        pred = model(data_stream_item).to('cpu')
        return torch.argmax(pred).item()

    def reset_state(self):
        self.float_data.clear_imgs()
