import os
import urllib.request
from tqdm import tqdm

class DownloadProgressBar(tqdm):
    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)

def download_dataset(url: str, output_path: str):
    """Downloads the dataset zip file from a URL with a progress bar."""
    print(f"Downloading dataset from {url}...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with DownloadProgressBar(unit='B', unit_scale=True, miniters=1, desc=url.split('/')[-1]) as t:
        urllib.request.urlretrieve(url, filename=output_path, reporthook=t.update_to)
    print(f"Download complete: {output_path}")

if __name__ == "__main__":
    pass
