"""
下载 Stanford Dogs Dataset
"""
import os
import urllib.request
import tarfile
import argparse
from tqdm import tqdm


# Stanford Dogs Dataset URLs
DATASET_URLS = {
    "images": "http://vision.stanford.edu/aditya86/ImageNetDogs/images.tar",
    "annotation": "http://vision.stanford.edu/aditya86/ImageNetDogs/annotation.tar",
    "lists": "http://vision.stanford.edu/aditya86/ImageNetDogs/lists.tar"
}


class DownloadProgressBar(tqdm):
    """下载进度条"""
    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)


def download_file(url: str, output_path: str):
    """下载文件"""
    print(f"Downloading {url}...")
    
    with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=os.path.basename(output_path)) as t:
        urllib.request.urlretrieve(url, output_path, reporthook=t.update_to)
    
    print(f"Downloaded: {output_path}")


def extract_tar(tar_path: str, extract_to: str):
    """解压 tar 文件"""
    print(f"Extracting {tar_path}...")
    
    with tarfile.open(tar_path, 'r') as tar:
        tar.extractall(extract_to)
    
    print(f"Extracted to: {extract_to}")


def download_stanford_dogs(output_dir: str, keep_tar: bool = False):
    """
    下载并解压 Stanford Dogs Dataset
    
    Args:
        output_dir: 输出目录
        keep_tar: 是否保留 tar 文件
    """
    os.makedirs(output_dir, exist_ok=True)
    
    for name, url in DATASET_URLS.items():
        tar_filename = os.path.basename(url)
        tar_path = os.path.join(output_dir, tar_filename)
        
        # 下载
        if not os.path.exists(tar_path):
            download_file(url, tar_path)
        else:
            print(f"File already exists: {tar_path}")
        
        # 解压
        extract_tar(tar_path, output_dir)
        
        # 删除 tar 文件（可选）
        if not keep_tar:
            os.remove(tar_path)
            print(f"Removed: {tar_path}")
    
    print("\n" + "=" * 50)
    print("Stanford Dogs Dataset 下载完成！")
    print("=" * 50)
    print(f"数据集路径: {output_dir}")
    print("\n目录结构:")
    print(f"  {output_dir}/")
    print(f"  ├── Images/          (120 个品种的图片)")
    print(f"  ├── Annotation/      (标注文件)")
    print(f"  └── lists/           (训练/测试划分)")
    print("\n开始训练:")
    print(f"  python -m training.train --data_root {output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Download Stanford Dogs Dataset")
    parser.add_argument(
        '--output_dir', 
        type=str, 
        default=r"D:\datasets\stanford_dogs",
        help="Output directory for the dataset"
    )
    parser.add_argument(
        '--keep_tar',
        action='store_true',
        help="Keep tar files after extraction"
    )
    
    args = parser.parse_args()
    
    download_stanford_dogs(args.output_dir, args.keep_tar)


if __name__ == "__main__":
    main()
